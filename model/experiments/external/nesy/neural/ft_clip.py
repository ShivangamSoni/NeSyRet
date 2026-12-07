"""Fine-tuned CLIP: the same [v;u] -> 512 -> 5 head as Path-A, but with gradients
reaching the backbone.

Every other neural component in this repo treats CLIP as a frozen feature
extractor. This module exists so the paper can answer the one baseline objection
that framing cannot: "the encoder was never trained." Two training regimes:

  "lora"   low-rank adapters on every attention projection of both towers
  "top<N>" the top N transformer blocks of both towers unfrozen full-rank,
           plus the final layer norms and the two projection heads

Lives in the package (not in Results/) because both the E3.1 baseline script and
nesy.encoders.ft_clip_encoder -- which re-exposes a trained backbone through the
frozen encoders' interface so E3.3 can rebuild the symbolic layer on top of it --
need to construct the identical architecture.
"""
from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn
from PIL import Image

from nesy import config
from nesy.data.imageio import open_rgb

RES = 224
HF = {"b32": "openai/clip-vit-base-patch32", "l14": "openai/clip-vit-large-patch14"}
# Micro-batch that fits an 8 GB card once activations are checkpointed. The
# optimizer still steps on the full hp["bs"] via gradient accumulation, so the
# recipe is identical across encoders and only the memory schedule differs.
MICRO = {"b32": 32, "l14": 8}


class FTClip(nn.Module):
    """CLIP with a trainable backbone + Path-A's head shape over [v;u].

    LayerNorm replaces Path-A's frozen train-split standardization: with a
    trainable encoder the feature statistics move during training, so buffers
    fitted once before the first step are stale by the end of epoch 1.
    """

    def __init__(self, clip, d, hidden=512, dropout=0.1):
        super().__init__()
        self.clip = clip
        self.norm = nn.LayerNorm(2 * d)
        self.head = nn.Sequential(nn.Linear(2 * d, hidden), nn.ReLU(), nn.Dropout(dropout),
                                  nn.Linear(hidden, config.NUM_CLASSES))

    def embed(self, px, ids, am):
        v = self.clip.get_image_features(pixel_values=px).pooler_output
        u = self.clip.get_text_features(input_ids=ids, attention_mask=am).pooler_output
        return v / v.norm(dim=-1, keepdim=True), u / u.norm(dim=-1, keepdim=True)

    def forward(self, px, ids, am):
        v, u = self.embed(px, ids, am)
        return self.head(self.norm(torch.cat([v, u], -1)))


def build_ft(key, mode, r=8, hidden=512, dropout=0.1, ckpt=True, device=None):
    """(model, processor, n_trainable) for encoder `key` under regime `mode`."""
    from transformers import CLIPModel, CLIPProcessor

    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    clip = CLIPModel.from_pretrained(HF[key])
    proc = CLIPProcessor.from_pretrained(HF[key])
    d = clip.config.projection_dim
    for p in clip.parameters():
        p.requires_grad_(False)
    if mode == "lora":
        from peft import LoraConfig, inject_adapter_in_model
        lc = LoraConfig(r=r, lora_alpha=2 * r, lora_dropout=0.05, bias="none",
                        target_modules=["q_proj", "k_proj", "v_proj", "out_proj"])
        clip = inject_adapter_in_model(lc, clip)
        for n, p in clip.named_parameters():
            p.requires_grad_("lora_" in n)
    else:
        n_top = int(mode.replace("top", ""))
        mods = []
        for tower in (clip.vision_model, clip.text_model):
            mods += list(tower.encoder.layers[-n_top:])
            mods.append(getattr(tower, "post_layernorm", None) or tower.final_layer_norm)
        mods += [clip.visual_projection, clip.text_projection]
        for m in mods:
            for p in m.parameters():
                p.requires_grad_(True)
    if ckpt:
        # use_reentrant=False: the reentrant path drops grads for inputs that do
        # not require them, which silently zeroes the LoRA adapters.
        clip.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model = FTClip(clip, d, hidden=hidden, dropout=dropout).to(device)
    return model, proc, sum(p.numel() for p in model.parameters() if p.requires_grad)


def trained_state(model):
    """Just the tensors training touched -- the frozen base is 1.7 GB and is
    reloaded from the HF checkpoint by build_ft()."""
    keep = {n for n, p in model.named_parameters() if p.requires_grad}
    keep |= {n for n, _ in model.named_buffers() if not n.startswith("clip.")}
    return {k: t.detach().cpu().clone() for k, t in model.state_dict().items() if k in keep}


def load_ft(key, device=None):
    """Rebuild a fine-tuned encoder from artifacts/weights/ft_<key>.pt."""
    p = config.WEIGHTS_DIR / f"ft_{key}.pt"
    if not p.exists():
        raise FileNotFoundError(f"{p} missing -- run Results/strong_baselines.py --export {key}")
    ck = torch.load(p, map_location="cpu", weights_only=False)
    hp = ck["hp"]
    model, proc, _ = build_ft(key, hp["mode"], r=hp.get("r", 8), hidden=hp.get("hidden", 512),
                              dropout=hp.get("dropout", 0.1), ckpt=False, device=device)
    missing, unexpected = model.load_state_dict(ck["state_dict"], strict=False)
    assert not unexpected, f"unexpected keys in {p}: {unexpected[:5]}"
    model.eval()
    return model, proc, hp


# --------------------------------------------------------------------------- #
# Preprocessing shared by the cache (E3.1) and on-the-fly encoding (E3.3)
# --------------------------------------------------------------------------- #
def crop_resize(im):
    """Canonical CLIP framing -> (3,224,224) uint8: resize shortest side to 224
    (bicubic) then center crop. Byte-identical to CLIPImageProcessor minus the
    rescale/normalize, which is done on GPU so the cache stays uint8."""
    w, h = im.size
    s = RES / min(w, h)
    im = im.resize((max(RES, round(w * s)), max(RES, round(h * s))), Image.BICUBIC)
    w, h = im.size
    l, t = (w - RES) // 2, (h - RES) // 2
    return np.asarray(im.crop((l, t, l + RES, t + RES)), np.uint8).transpose(2, 0, 1)


def load_px(paths, verbose=False):
    """(N,3,224,224) uint8 for arbitrary project-relative paths."""
    out = np.zeros((len(paths), 3, RES, RES), np.uint8)
    for i, p in enumerate(paths):
        try:
            im = open_rgb(p)
        except Exception as e:
            print(f"  [warn] cannot open {p}: {e}; gray placeholder")
            im = Image.new("RGB", (RES, RES), (127, 127, 127))
        out[i] = crop_resize(im)
        if verbose and (i + 1) % 500 == 0:
            print(f"  [px] {i + 1}/{len(paths)}", flush=True)
    return out


def norm_stats(proc, device):
    m = torch.tensor(proc.image_processor.image_mean, device=device).view(1, 3, 1, 1)
    s = torch.tensor(proc.image_processor.image_std, device=device).view(1, 3, 1, 1)
    return m, s


def tokens(proc, texts):
    t = proc.tokenizer([x if isinstance(x, str) else "" for x in texts], return_tensors="pt",
                       padding="max_length", max_length=77, truncation=True)
    return t["input_ids"], t["attention_mask"]
