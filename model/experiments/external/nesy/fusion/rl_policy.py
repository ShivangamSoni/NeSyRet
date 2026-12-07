"""
Learnable inference-time decision policy: verifiable-reward bootstrap + DPO.

Parameterization: a small policy pi_theta over per-sample state features (neural
probs, confidence, fired content rules, fired x rule-precision, emotion 6-d)
emits a 5-d adjustment Delta added to the neural logits; the final label is
argmax(neural_logits + Delta). The output head is zero-initialised, so training
starts at Delta=0 (exactly the neural path) and learns to use the rules/emotion
in the state.

Bootstrap (train_rlvr): REINFORCE against a *verifiable* programmatic reward --
class-balanced correctness -- needing no preference data; targets balanced
accuracy and provides the reference policy for preference alignment.

Preference alignment (train_dpo): DPO on pairwise preference annotations, KL-
anchored to the bootstrap policy, plus a class-balanced correctness anchor that
keeps the policy calibrated on the full label distribution.
"""
from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from nesy import config
from nesy.metrics import compute_metrics
from nesy.base import set_seed

_dev = "cuda" if torch.cuda.is_available() else "cpu"

RL_CFG = {"hidden": 32, "epochs": 300, "lr": 3e-3, "batch_size": 256,
          "entropy_coef": 0.01, "override_penalty": 0.0}


def _softmax(z):
    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


def build_state(neural_logits, fired_mat, rprec_vec, emotion):
    """Per-sample policy state: [probs(5), conf(1), fired(4), fired*prec(4), emotion(6)] -> (N,20)."""
    probs = _softmax(neural_logits)
    conf = probs.max(1, keepdims=True)
    fired = fired_mat.astype(np.float32)
    fired_prec = fired * rprec_vec[None, :]
    return np.concatenate([probs, conf, fired, fired_prec, emotion], axis=1).astype(np.float32)


class PolicyNet(nn.Module):
    def __init__(self, in_dim, n_classes=config.NUM_CLASSES, hidden=32):
        super().__init__()
        self.body = nn.Sequential(nn.Linear(in_dim, hidden), nn.ReLU())
        self.head = nn.Linear(hidden, n_classes)
        nn.init.zeros_(self.head.weight)
        nn.init.zeros_(self.head.bias)   # warm-start: Delta = 0 => policy == neural

    def forward(self, s):
        return self.head(self.body(s))


class LinearEvidencePolicy(nn.Module):
    """Deployed decision layer: fully LINEAR over the state, with structural
    constraints that make every decision exactly decomposable:

      * fired-rule features may only ADD evidence, and only to their OWN class
        (ReLU-constrained weights, class-aligned scatter);
      * neural probabilities, confidence, and emotion scores enter through an
        unconstrained linear map (exact per-feature attributions);
      * zero/near-zero init => warm start at the neural decision.

    State layout: [probs(K), conf(1), fired(R), fired*prec(R), emo(6)];
    deployed K=5 classes, R=4 rules; rule_classes maps rule j -> its class index."""

    def __init__(self, in_dim, n_classes=config.NUM_CLASSES, rule_classes=None):
        super().__init__()
        if rule_classes is None:
            rule_classes = [config.LABEL_TO_IDX[c] for c in config.STEREO_CLASSES]
        K, R = n_classes, len(rule_classes)
        assert in_dim == K + 1 + 2 * R + 6, f"unexpected state dim {in_dim} (K={K}, R={R})"
        self._k, self._r = K, R
        self.free = nn.Linear(K + 1 + 6, n_classes)          # probs+conf+emo -> all classes
        nn.init.zeros_(self.free.weight)
        nn.init.zeros_(self.free.bias)
        self.w_fired = nn.Parameter(torch.full((R,), 0.01))  # rule -> own class only
        self.w_fprec = nn.Parameter(torch.full((R,), 0.01))
        idx_free = torch.tensor(list(range(K + 1)) + list(range(K + 1 + 2 * R, in_dim)))
        self.register_buffer("idx_free", idx_free)
        self.register_buffer("stereo_idx", torch.tensor(list(rule_classes)))

    def forward(self, s):
        K, R = self._k, self._r
        delta = self.free(s[:, self.idx_free])
        contrib = (s[:, K + 1:K + 1 + R] * torch.relu(self.w_fired)
                   + s[:, K + 1 + R:K + 1 + 2 * R] * torch.relu(self.w_fprec))   # (N,R) >= 0
        return delta.index_add(1, self.stereo_idx, contrib)

    def rule_weights(self):
        return (torch.relu(self.w_fired).detach().cpu().numpy(),
                torch.relu(self.w_fprec).detach().cpu().numpy())


def balanced_weights(y, k=config.NUM_CLASSES):
    cnt = np.bincount(y, minlength=k).astype(np.float32)
    return cnt.sum() / (k * np.clip(cnt, 1.0, None))


@torch.no_grad()
def greedy_pred(policy, neural_logits, state):
    policy.eval()
    nl = torch.from_numpy(neural_logits).float().to(_dev)
    s = torch.from_numpy(state).float().to(_dev)
    return (nl + policy(s)).argmax(1).cpu().numpy()


def train_rlvr(neural_logits, state, y, train_mask, val_mask, cfg=None,
               class_weight=None, seed=config.SEED, verbose=False, policy_ctor=None):
    """REINFORCE on the one-step decision; reward = class-balanced correctness.
    policy_ctor(in_dim) -> nn.Module optionally overrides the PolicyNet architecture."""
    cfg = cfg or RL_CFG
    set_seed(seed)
    w = class_weight if class_weight is not None else balanced_weights(y[train_mask])
    wt = torch.tensor(w, dtype=torch.float32, device=_dev)
    NL = torch.from_numpy(neural_logits).float().to(_dev)
    S = torch.from_numpy(state).float().to(_dev)
    Y = torch.from_numpy(y).long().to(_dev)
    npred = NL.argmax(1)

    ctor = policy_ctor or (lambda d: PolicyNet(d, hidden=cfg["hidden"]))
    policy = ctor(state.shape[1]).to(_dev)
    opt = torch.optim.Adam(policy.parameters(), lr=cfg["lr"])
    tr = np.where(train_mask)[0]
    best_f1, best_state = -1.0, None
    for ep in range(cfg["epochs"]):
        policy.train()
        np.random.shuffle(tr)
        for i in range(0, len(tr), cfg["batch_size"]):
            bi = torch.from_numpy(tr[i:i + cfg["batch_size"]]).long().to(_dev)
            logits = NL[bi] + policy(S[bi])
            logp = torch.log_softmax(logits, 1)
            p = logp.exp()
            a = torch.multinomial(p, 1).squeeze(1)
            logpa = logp.gather(1, a[:, None]).squeeze(1)
            r = wt[Y[bi]] * (a == Y[bi]).float()
            if cfg["override_penalty"] > 0:
                r = r - cfg["override_penalty"] * (a != npred[bi]).float()
            ent = -(p * logp).sum(1).mean()
            loss = -((r - r.mean()).detach() * logpa).mean() - cfg["entropy_coef"] * ent
            opt.zero_grad()
            loss.backward()
            opt.step()
        f1 = compute_metrics(y[val_mask], greedy_pred(policy, neural_logits[val_mask], state[val_mask]))["macro_f1"]
        if f1 > best_f1:
            best_f1 = f1
            best_state = {k: v.detach().cpu().clone() for k, v in policy.state_dict().items()}
        if verbose and ep % 50 == 0:
            print(f"  ep {ep:>3}  val macroF1={f1:.3f}")
    policy.load_state_dict(best_state)
    return policy, best_f1


# --------------------------------------------------------------------------- #
# R4 -- DPO (Direct Preference Optimization) on the decision policy
# --------------------------------------------------------------------------- #
@torch.no_grad()
def pref_eval(neural_logits, policy, state, rows, a_w, a_l):
    """On preference pairs (rows, chosen a_w, rejected a_l), return
    (chosen>rejected rate, greedy win-rate = greedy label == chosen)."""
    policy.eval()
    nl = torch.from_numpy(neural_logits[rows]).float().to(_dev)
    s = torch.from_numpy(state[rows]).float().to(_dev)
    logits = nl + policy(s)
    logp = torch.log_softmax(logits, 1).cpu().numpy()
    r = np.arange(len(rows))
    cgr = float((logp[r, a_w] > logp[r, a_l]).mean())
    win = float((logits.argmax(1).cpu().numpy() == a_w).mean())
    return cgr, win


def train_dpo(neural_logits, state, ref_policy, rows, a_w, a_l, val=None,
              anchor_rows=None, anchor_y=None, anchor_coef=0.0, class_weight=None,
              beta=0.1, epochs=200, lr=1e-3, batch_size=64, seed=config.SEED, verbose=False,
              policy_ctor=None):
    """DPO: fine-tune a COPY of ref_policy to prefer the chosen action a_w over the
    rejected a_l at each pair's state, regularised toward ref_policy (strength beta).

    The decision is a single label ('one-token response'), so the per-response
    log-prob is log softmax(neural_logits + Delta_theta(state))[action]. Loss:
        -log sigmoid( beta * [ (logp_th(a_w) - logp_th(a_l)) - (logp_ref(a_w) - logp_ref(a_l)) ] ).

    CORRECTNESS ANCHOR (anchor_coef>0): add a class-balanced cross-entropy to the gold
    label over `anchor_rows` (e.g. all train+val) each step. The R3 pairs are a biased,
    disagreement-only subsample; without this anchor DPO over-optimises them and drops
    minority classes off the full distribution. class_weight defaults to balanced.

    `val` = optional held-out (rows, a_w, a_l) for checkpoint selection (chosen>rejected).
    Returns (policy, best_val_chosen>rejected)."""
    set_seed(seed)
    if policy_ctor is None:
        hidden = ref_policy.head.in_features
        policy_ctor = lambda d: PolicyNet(d, hidden=hidden)
    NL = torch.from_numpy(neural_logits).float().to(_dev)
    S = torch.from_numpy(state).float().to(_dev)
    R = torch.from_numpy(np.asarray(rows)).long().to(_dev)
    AW = torch.from_numpy(np.asarray(a_w)).long().to(_dev)
    AL = torch.from_numpy(np.asarray(a_l)).long().to(_dev)

    anchor = anchor_rows is not None and anchor_coef > 0
    if anchor:
        AR = torch.from_numpy(np.asarray(anchor_rows)).long().to(_dev)
        AY = torch.from_numpy(np.asarray(anchor_y)).long().to(_dev)
        w = class_weight if class_weight is not None else balanced_weights(np.asarray(anchor_y))
        wt = torch.tensor(w, dtype=torch.float32, device=_dev)

    policy = policy_ctor(state.shape[1]).to(_dev)
    policy.load_state_dict(ref_policy.state_dict())              # start AT the reference
    ref = policy_ctor(state.shape[1]).to(_dev)
    ref.load_state_dict(ref_policy.state_dict())
    ref.eval()
    for p in ref.parameters():
        p.requires_grad_(False)

    opt = torch.optim.Adam(policy.parameters(), lr=lr)
    vr, vw, vl = val if val is not None else (np.asarray(rows), np.asarray(a_w), np.asarray(a_l))
    order = np.arange(len(R))
    best, best_state = -1.0, None
    for ep in range(epochs):
        policy.train()
        np.random.shuffle(order)
        for k in range(0, len(order), batch_size):
            b = torch.from_numpy(order[k:k + batch_size]).long().to(_dev)
            rb, awb, alb = R[b], AW[b], AL[b]
            base = NL[rb]
            logp = torch.log_softmax(base + policy(S[rb]), 1)
            with torch.no_grad():
                logp_ref = torch.log_softmax(base + ref(S[rb]), 1)
            pi = logp.gather(1, awb[:, None]).squeeze(1) - logp.gather(1, alb[:, None]).squeeze(1)
            rf = logp_ref.gather(1, awb[:, None]).squeeze(1) - logp_ref.gather(1, alb[:, None]).squeeze(1)
            loss = -F.logsigmoid(beta * (pi - rf)).mean()
            if anchor:                                          # class-balanced correctness anchor
                ab = torch.from_numpy(np.random.choice(len(AR), min(batch_size, len(AR)), replace=False)).long().to(_dev)
                loss = loss + anchor_coef * F.cross_entropy(NL[AR[ab]] + policy(S[AR[ab]]), AY[ab], weight=wt)
            opt.zero_grad()
            loss.backward()
            opt.step()
        cgr, _ = pref_eval(neural_logits, policy, state, vr, vw, vl)
        if cgr > best:
            best = cgr
            best_state = {k: v.detach().cpu().clone() for k, v in policy.state_dict().items()}
        if verbose and ep % 25 == 0:
            print(f"  ep {ep:>3}  val chosen>rej={cgr:.3f}")
    policy.load_state_dict(best_state)
    return policy, best
