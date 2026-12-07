"""Audit a rule set for vacuous literals (explanation quality; no labels read).

    python code/eval/rule_audit.py [--rules features/rules/gold_rules_both/rules_tuned.json --key goldtrain --features both --tag _gold_both]

A literal `concept > cut` is vacuous when the cut sits below almost every document's
value (the literal is true for nearly everything and explains nothing); a negated literal
is vacuous when its cut sits above almost every value. The quantile of each cut is
measured on the induction half of the MAMI train sample, where the cuts were set. Reports
per query the clauses with their literal quantiles, the share of vacuous literals
(quantile < 0.02 for positive, > 0.98 for negated) and of clauses that fire for more
than half of the induction-half documents, for the greedy and the tuned rules.
Writes results/derived/eval/rule_audit.md.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "code", "model"))
from freeze import prompt_columns, bank_columns, clip_arrays, load_blind_prompts, TAG, FEAT, ConceptBank, dnf, load_sample, QUERIES  # noqa: E402




def audit(rules, X, colpos, tag):
    L = [f"## {tag}", ""]
    n_lit = n_vac = n_cl = n_wide = 0
    for q in QUERIES:
        L.append(f"**{q}**")
        for i, cl in enumerate(rules.get(q, []), 1):
            parts, fire = [], np.ones(len(X), bool)
            for lit in cl["literals"]:
                feat, cut, neg = dnf.parse(lit)
                col = X[:, colpos[feat]]
                qt = float((col <= cut).mean())
                v = col > cut
                fire &= (~v if neg else v)
                vac = (qt < 0.02 and not neg) or (qt > 0.98 and neg)
                n_lit += 1; n_vac += vac
                parts.append(f"{'NOT ' if neg else ''}{feat.split(chr(34))[1]} > {cut:+.3f} (q{qt:.2f}{' VACUOUS' if vac else ''})")
            cov = float(fire.mean()); n_cl += 1; n_wide += cov > 0.5
            w = cl.get("weight", cl.get("precision", float("nan")))
            L.append(f"- clause {i} [w={w:.2f}, fires for {cov:.0%} of induction docs]: " + " AND ".join(parts))
        L.append("")
    L.insert(2, f"Literals {n_lit}, vacuous {n_vac} ({n_vac / n_lit:.0%}); clauses {n_cl}, firing for more than half the documents {n_wide} ({n_wide / n_cl:.0%}).")
    L.insert(3, "")
    return L, n_vac / n_lit, n_wide / n_cl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rules", default=os.path.join(FEAT, "rules", "gold_rules_both", "rules_tuned.json"))
    ap.add_argument("--key", default="goldtrain")
    ap.add_argument("--features", choices=["clip", "both"], default="both")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    prompts = load_blind_prompts()
    bank = ConceptBank.from_files(os.path.join(FEAT, "concept_bank", f"{TAG}.npz"), os.path.join(FEAT, "concept_bank", f"{TAG}.json"))
    sample = load_sample(); ids = [r["id"] for r in sample]
    induct = np.array([r["half"] == "induction" for r in sample])
    V, U = clip_arrays("mami_train", "u_text_norm", ids)
    fb, _ = bank_columns(TAG, "mami_train", ids)
    frame = pd.concat([fb, prompt_columns(bank, U, V, prompts)], axis=1)
    if a.features == "both":
        sys.path.insert(0, os.path.join(ROOT, "code", "model"))
        from frames import attr_frame
        A, cov = attr_frame("induction", ids); frame = pd.concat([frame, A], axis=1)
    X = frame.to_numpy(np.float32)[induct]; colpos = {c: j for j, c in enumerate(frame.columns)}
    tuned = json.load(open(a.rules, encoding="utf-8"))
    if a.key:
        tuned = tuned[a.key]
    gp = os.path.join(os.path.dirname(a.rules), "rules_greedy.json")
    greedy = json.load(open(gp, encoding="utf-8")) if os.path.isfile(gp) else None
    L = ["# Rule audit: vacuous literals and over-wide clauses", "", f"Generated {time.strftime('%Y-%m-%d %H:%M')} on the induction half ({int(induct.sum())} docs). Rules `{os.path.relpath(a.rules, ROOT)}`.", ""]
    Lt, vt, wt = audit(tuned, X, colpos, "Tuned")
    if greedy is not None:
        Lg, vg, wg = audit(greedy, X, colpos, "Greedy (untuned)")
        L += [f"Summary: greedy vacuous literals {vg:.0%}, wide clauses {wg:.0%}; tuned vacuous literals {vt:.0%}, wide clauses {wt:.0%}.", ""] + Lt + Lg
    else:
        L += [f"Summary: tuned vacuous literals {vt:.0%}, wide clauses {wt:.0%}.", ""] + Lt
    out = os.path.join(ROOT, "results", "derived", "eval", f"rule_audit{a.tag}.md")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[:6])); print(f"[audit] -> {out}")


if __name__ == "__main__":
    main()
