"""Induction of one formula per clause, and the ranking tuning of its numbers.

Induction (greedy DNF). Every predicate becomes literals at its 50th, 75th and 90th percentile
over the training rows, plus their negations; literals true on more than 90% of the rows are
dropped. For one clause: the 40 best single literals by F_beta (beta 0.5, precision-leaning)
form a pool; conjunctions of up to three of them are enumerated under a support floor
(config.MIN_SUPPORT) and a precision floor; clauses are added greedily while the formula's
F_beta improves, up to WIDTH[0] clauses. At most one negated literal per clause.

Tuning. The structure is kept; each cut receives a shift and each clause a weight, fitted by a
pairwise ranking loss on the training rows (Adam, config.STEPS steps of 64 positive / 64
negative pairs), every cut clamped into the training rows' 2nd to 98th percentile of its
predicate so no literal drifts into one that is always true. Three seeds are fitted; the
model's score is their mean and no seed is selected on any label.
"""
import numpy as np

from . import config

QUANTILES = (0.50, 0.75, 0.90)
BETA = 0.5
POOL = 40
MAX_NEG = 1
MAX_SUPPORT_FRAC = 0.90
MIN_PREC_ABS, MIN_LIFT, PREC_CAP = 0.35, 3.0, 0.80
CAND_CAP = 2000


def _fbeta(tp, fp, n_pos, beta=BETA):
    p = tp / max(tp + fp, 1); r = tp / max(n_pos, 1); b2 = beta * beta
    return (1 + b2) * p * r / max(b2 * p + r, 1e-9), p, r


def build_literals(frame, calib):
    """(N, n_lit) boolean literal matrix, names and negation flags."""
    cols, names = [], []
    for name in frame.columns:
        v = frame[name].to_numpy()
        for cut in np.unique(np.quantile(v[calib], QUANTILES)):
            cols.append(v > cut); names.append(f"{name}>{cut:.3f}")
    L = np.stack(cols, 1); L = np.concatenate([L, ~L], 1)
    neg = np.array([False] * len(names) + [True] * len(names)); names = names + [f"NOT {n}" for n in names]
    keep = L[calib].mean(0) <= MAX_SUPPORT_FRAC
    return L[:, keep], [n for n, k in zip(names, keep) if k], neg[keep]


def induce_clause_formula(Lc, names, neg, is_c, max_clauses, max_len, min_support):
    """Greedy DNF for one clause over the calibration rows of the literal matrix."""
    n_pos = int(is_c.sum()); floor = max(MIN_PREC_ABS, min(MIN_LIFT * n_pos / len(is_c), PREC_CAP))
    feat = [(n[4:] if n.startswith("NOT ") else n).split(">")[0] for n in names]

    def score(fired):
        tp = int((fired & is_c).sum()); return _fbeta(tp, int(fired.sum()) - tp, n_pos)

    singles = [(score(Lc[:, i])[0], i) for i in range(Lc.shape[1]) if Lc[:, i].sum() >= min_support]
    pool = [i for _, i in sorted(singles, reverse=True)[:POOL]]
    cands = []

    def consider(idx, fired):
        if fired.sum() < min_support:
            return None
        if len({feat[i] for i in idx}) < len(idx):
            return None
        if sum(neg[i] for i in idx) <= MAX_NEG and not all(neg[i] for i in idx):
            fb, p, r = score(fired)
            if p >= floor:
                cands.append((fb, p, r, idx, fired))
        return fired

    for a in range(len(pool)):
        fa = consider((pool[a],), Lc[:, pool[a]])
        if fa is None or max_len < 2:
            continue
        for b in range(a + 1, len(pool)):
            fab = consider((pool[a], pool[b]), fa & Lc[:, pool[b]])
            if fab is None or max_len < 3:
                continue
            for d in range(b + 1, len(pool)):
                consider((pool[a], pool[b], pool[d]), fab & Lc[:, pool[d]])
    cands.sort(key=lambda t: -t[0]); cands = cands[:CAND_CAP]
    chosen, fired_dnf, best_fb = [], np.zeros(len(is_c), bool), -1.0
    for _ in range(max_clauses):
        gain = None
        for fb, p, r, idx, fired in cands:
            u_fb = score(fired_dnf | fired)[0]
            if u_fb > best_fb and (gain is None or u_fb > gain[0]):
                gain = (u_fb, p, r, idx, fired)
        if gain is None:
            break
        best_fb, fired_dnf = gain[0], fired_dnf | gain[4]
        chosen.append({"literals": [names[i] for i in gain[3]], "precision": round(gain[1], 4), "recall": round(gain[2], 4), "support": int(gain[4].sum())})
    return chosen


def greedy_formulas(frame, Y, calib, width=config.WIDTH, min_support=config.MIN_SUPPORT):
    """One greedy formula per clause. Y: N x 12 binary labels; calib: the training rows."""
    L, names, neg = build_literals(frame, calib); Lc = L[calib]; out = {}
    for qi, q in enumerate(config.QUERIES):
        out[q] = induce_clause_formula(Lc, names, neg, Y[calib, qi] == 1, width[0], width[1], min_support)
        print(f"  [induce] {q}: {len(out[q])} clause(s)", flush=True)
    return out


def cut_bounds(frame, calib, lo=config.CUT_BOUNDS[0], hi=config.CUT_BOUNDS[1]):
    Xi = frame.to_numpy(np.float32)[calib]
    return {c: (float(np.quantile(Xi[:, j], lo)), float(np.quantile(Xi[:, j], hi))) for j, c in enumerate(frame.columns)}


def tune(rules, frame, Y, calib, tau=config.TAU, steps=config.STEPS, lr=0.02, seed=0, bounds=None, decimals=6):
    """Tune cut shifts and clause weights by a pairwise ranking loss. Returns (N x 12 soft scores, tuned formulas)."""
    import torch
    from .scoring import parse
    torch.manual_seed(seed)
    X = torch.tensor(frame.to_numpy(np.float32)); colpos = {c: j for j, c in enumerate(frame.columns)}
    out = np.zeros((len(frame), len(config.QUERIES)), np.float32); tuned = {}
    for qi, q in enumerate(config.QUERIES):
        cls = rules.get(q, [])
        if not cls:
            continue
        lits = [[parse(l) for l in cl["literals"]] for cl in cls]
        cuts0 = [torch.tensor([c for _, c, _ in cl]) for cl in lits]
        shifts = [torch.zeros(len(cl), requires_grad=True) for cl in lits]
        logw = torch.tensor([float(np.log(max(cl["precision"], 1e-3))) for cl in cls], requires_grad=True)
        cols = [[colpos[f] for f, _, _ in cl] for cl in lits]; negs = [torch.tensor([float(n) for _, _, n in cl]) for cl in lits]
        if bounds is not None:
            lo_s = [torch.tensor([bounds[f][0] for f, _, _ in cl]) - c0 for cl, c0 in zip(lits, cuts0)]
            hi_s = [torch.tensor([bounds[f][1] for f, _, _ in cl]) - c0 for cl, c0 in zip(lits, cuts0)]

        def score(idx):
            nf = torch.ones(len(idx), dtype=torch.float64)
            for ci in range(len(cls)):
                x = X[idx][:, cols[ci]].double()
                s = torch.sigmoid((x - (cuts0[ci] + shifts[ci]).double()) / tau); s = torch.where(negs[ci].bool(), 1 - s, s)
                nf = nf * (1 - torch.sigmoid(logw[ci]).double() * s.prod(1))
            return 1 - nf

        y = Y[:, qi]; pos = np.where(calib & (y == 1))[0]; neg = np.where(calib & (y == 0))[0]
        if len(pos) < 5:
            continue
        opt = torch.optim.Adam(shifts + [logw], lr=lr); rng = np.random.default_rng(seed)
        for _ in range(steps):
            p = torch.tensor(rng.choice(pos, 64)); n = torch.tensor(rng.choice(neg, 64))
            loss = -torch.log(torch.sigmoid((score(p) - score(n)) * 10) + 1e-9).mean() + 1e-2 * sum((s ** 2).sum() for s in shifts)
            opt.zero_grad(); loss.backward(); opt.step()
            if bounds is not None:
                with torch.no_grad():
                    for s, lo, hi in zip(shifts, lo_s, hi_s):
                        s.copy_(torch.maximum(torch.minimum(s, hi), lo))
        with torch.no_grad():
            out[:, qi] = score(torch.arange(len(frame))).float().numpy()
        tuned[q] = [{"literals": [f"{'NOT ' if n else ''}{f}>{c + float(s):.{decimals}f}" for (f, c, n), s in zip(cl, sh.detach())],
                     "weight": float(torch.sigmoid(w))} for cl, sh, w in zip(lits, shifts, logw.detach())]
    return out, tuned


def fit(frame, Y, calib, width=config.WIDTH, seeds=config.SEEDS, bounded=True, min_support=config.MIN_SUPPORT, log=print):
    """Greedy induction, then tuning under each seed. -> (mean soft scores over all rows, [tuned formulas per seed], greedy formulas)."""
    log("[fit] greedy induction"); greedy = greedy_formulas(frame, Y, calib, width, min_support)
    b = cut_bounds(frame, calib) if bounded else None; runs = []
    for s in seeds:
        log(f"[fit] tuning seed {s}"); runs.append(tune(greedy, frame, Y, calib, seed=s, bounds=b))
    return np.mean([sc for sc, _ in runs], 0), [t for _, t in runs], greedy
