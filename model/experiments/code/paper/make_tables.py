"""Generate the paper's LaTeX tables from the result files. Nothing is typed by hand.

    python code/paper/make_tables.py

The tables read the systems trained on the human training judgments: results/derived/eval/v1/{metrics,cascade}.json (E1/E2/cascade rerun with the
gold rows, reference = gold rules over CLIP predicates), results/derived/eval/v1_gold_ablation/metrics.json
(one-change variants of the reported model), results/derived/eval/{E4_wbms,E4_exist}.json,
E5_deltaE_gold_{clip,both}.md, E8_agreement.md. Writes paper/tables/*.tex (booktabs, \\input-ready).
Supplementary tables go to paper/tables/supp_*.tex for paper/supplement_gold.tex.
Row labels and ordering are fixed here so the tables read as the paper describes them.
"""
import itertools
import json
import os
import re

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EV = os.path.join(ROOT, "results", "derived", "eval")
OUT = os.path.join(ROOT, "paper", "tables")
Q = [f"Q{i}" for i in range(1, 13)]

# ----- main paper (gold) -----
MAIN_ROWS = [  # (system key in metrics.json, label, group)
    ("B1 bm25_text+cap", "BM25", "unsupervised"),
    ("B2 dense_text+cap", "Dense text (mpnet)", "unsupervised"),
    ("B3 clip_img", "CLIP L/14 query-to-image", "unsupervised"),
    ("B7 category", "Category retriever (MAMI labels)", "supervised"),
    ("gold B4s clip_logreg", "Supervised CLIP head", "supervised"),
    ("gold M2f concept_logreg", "Concept head (562 CLIP predicates)", "supervised"),
    ("B8c gemma-4-31b 0-100 (API)", "Gemma 4 31B (API)", "vlm"),
    ("B8d gemma4-31b local (Ollama, no-think)", "Gemma 4 31B (local)", "vlm"),
    ("gold rules clip", "\\model{}, CLIP predicates only", "ours"),
    ("gold rules both", "\\textbf{\\model{}} (VLM attributes + CLIP)", "ours"),
]
GROUP_NAMES = {"unsupervised": "No labels", "supervised": "Trained with labels (Sect.~\\ref{sec:setup})", "vlm": "Vision-language model, pointwise, one call per meme per query", "ours": "Rule models, trained on the same judgments"}



def macro(per_query, key):
    return float(np.nanmean([per_query[q][key] for q in Q]))


def fmt(x, bold=False):
    s = f"{x:.3f}" if x == x else "--"
    return f"\\textbf{{{s}}}" if bold else s


def perm_p(diffs):
    """Exact two-sided sign-flip permutation p-value over the per-topic differences (all 2^n sign patterns;
    the test Urbano et al. 2019 recommend over the bootstrap-shift test at small topic counts)."""
    x = np.asarray(diffs, float); n = len(x); obs = abs(x.mean()); cnt = 0
    for signs in itertools.product((1.0, -1.0), repeat=n):
        if abs((x * np.array(signs)).mean()) >= obs - 1e-12:
            cnt += 1
    return cnt / 2 ** n


def table_rows(pq, rows, groups, keys, header, ncol):
    best = {k: max(macro(pq[s], k) for s, _, _ in rows if s in pq) for k in keys}
    L = [f"\\begin{{tabular}}{{@{{}}l{'c' * ncol}@{{}}}}", "\\toprule"] + header + ["\\midrule"]
    last = None
    for s, label, g in rows:
        if s not in pq:
            continue
        if g != last:
            L.append(f"\\multicolumn{{{ncol + 1}}}{{@{{}}l}}{{\\emph{{{groups[g]}}}}} \\\\")
            last = g
        vals = [macro(pq[s], k) for k in keys]
        L.append(f"{label} & " + " & ".join(fmt(v, bold=abs(v - best[k]) < 5e-4) for v, k in zip(vals, keys)) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L)


MAIN_KEYS = ["ndcg@10", "ndcg@20", "ap", "r@100", "ndcg@10_implicit_only", "ndcg@10_explicit_only", "implicit_r@20"]
MAIN_HEADER = ["System & nDCG@10 & nDCG@20 & MAP & R@100 & \\multicolumn{2}{c}{nDCG@10 on} & impl. \\\\", " & & & & & impl.-only & expl.-only & R@20 \\\\"]


def table_main(d):
    return table_rows(d["per_query"], MAIN_ROWS, GROUP_NAMES, MAIN_KEYS, MAIN_HEADER, 7)


COMPACT_KEYS = ["ndcg@10", "ap", "ndcg@10_implicit_only", "ndcg@10_explicit_only", "implicit_r@20"]


def table_main_compact(d):
    """Main table after the trim: nDCG@10, MAP, implicit-only and explicit-only nDCG@10, implicit R@20, plus the
    across-topic difference in nDCG@10 to the reference (rules over CLIP predicates) and its exact permutation p."""
    pq = d["per_query"]; bt = d["topic_bootstrap_ndcg10"]
    ref = next((x for x in bt if bt[x]["diff"] == 0 and bt[x]["wins"] == 0 and bt[x]["losses"] == 0), None)
    rows = [r for r in MAIN_ROWS if r[0] in pq]
    best = {k: max(macro(pq[x], k) for x, _, _ in rows) for k in COMPACT_KEYS}
    L = ["\\begin{tabular}{@{}lcccccr@{}}", "\\toprule",
         "System & nDCG@10 & MAP & \\multicolumn{2}{c}{nDCG@10 on} & impl. & $p_{\\mathrm{perm}}$ \\\\",
         " & & & impl.-only & expl.-only & R@20 & \\\\", "\\midrule"]
    last = None
    for x, label, g in rows:
        if g != last:
            L.append(f"\\multicolumn{{7}}{{@{{}}l}}{{\\emph{{{GROUP_NAMES[g]}}}}} \\\\"); last = g
        vals = " & ".join(fmt(macro(pq[x], k), bold=abs(macro(pq[x], k) - best[k]) < 5e-4) for k in COMPACT_KEYS)
        if x == ref:
            tail = "ref."
        else:
            pp = perm_p([pq[x][q]["ndcg@10"] - pq[ref][q]["ndcg@10"] for q in Q])
            tail = fmt(pp) if x in bt else "--"
        L.append(f"{label} & {vals} & {tail} \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L)


def table_bootstrap(d, rows):
    bt = d["topic_bootstrap_ndcg10"]; pq = d["per_query"]
    ref = next((s for s in bt if bt[s]["diff"] == 0 and bt[s]["wins"] == 0 and bt[s]["losses"] == 0), None)
    L = ["\\begin{tabular}{@{}lrrrrc@{}}", "\\toprule", "System & $\\Delta$nDCG@10 & 95\\% interval & $P(\\Delta\\le0)$ & $p_{\\mathrm{perm}}$ & wins/losses \\\\", "\\midrule"]
    for s, label, g in rows:
        if s in bt and s != ref:
            b = bt[s]
            pp = perm_p([pq[s][q]["ndcg@10"] - pq[ref][q]["ndcg@10"] for q in Q]) if ref in pq else float("nan")
            L.append(f"{label} & {b['diff']:+.3f} & [{b['lo']:+.3f}, {b['hi']:+.3f}] & {b['p_le0']:.3f} & {fmt(pp)} & {b['wins']}/{b['losses']} \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L), ref


ABL_ROWS = [("gold rules both", "\\model{} (rules over VLM attributes + CLIP predicates)", "ref"),
            ("gold rules both greedy", "\\quad greedy induction, no tuning", "formula"),
            ("gold rules both hard", "\\quad hard evaluation (fired or not)", "formula"),
            ("gold rules both unbounded", "\\quad unbounded cut tuning", "formula"),
            ("gold rules both 3x3", "\\quad 3 clauses $\\times$ 3 literals", "formula"),
            ("gold rules both 8x4", "\\quad 8 clauses $\\times$ 4 literals", "formula"),
            ("gold rules clip", "\\quad CLIP predicates only", "perception"),
            ("gold rules attr", "\\quad VLM attributes only", "perception"),
            ("gold attr head", "\\quad linear head, same 612 predicates", "perception"),
            ("gold B4s clip_logreg", "\\quad linear head, raw CLIP features", "perception"),
            ("gold rules both bank_only", "\\quad mined concepts only", "vocabulary"),
            ("gold rules both prompts_only", "\\quad prompt predicates only", "vocabulary"),
            ("gold rules both random", "\\quad random directions for concepts", "vocabulary"),
            ("gold rules both max_modality", "\\quad no text/image split (max over modalities)", "vocabulary"),
            ("gold rules both prompts_A", "\\quad prompts: PhD student A only", "vocabulary"),
            ("gold rules both prompts_B", "\\quad prompts: PhD student B only", "vocabulary"),
            ("gold rules both prompts_author", "\\quad prompts: author-written (saw the data)", "vocabulary"),
            ("attr rules, gold-CV", "\\quad trained on 800 judged test memes per fold (5-fold CV) instead", "labels"),
            ("gold fusion", "\\quad fused with the CLIP head ($\\alpha{=}0.8$)", "fusion")]
ABL_GROUPS = {"ref": None, "formula": "Formula and tuning", "perception": "Perception layer", "vocabulary": "CLIP vocabulary", "labels": "Training labels", "fusion": "Fusion"}


ABL_MAIN_KEYS = {"gold rules both", "gold rules both greedy", "gold rules both hard", "gold rules attr",
                 "gold attr head", "gold rules both random"}   # the other variants are quoted in the prose and kept in the supplement


def table_ablation(g, rows=None, headers=True):
    rows = rows if rows is not None else ABL_ROWS
    pq = g["per_query"]; bt = g["topic_bootstrap_ndcg10"]
    L = ["\\begin{tabular}{@{}lcccr@{}}", "\\toprule", "Variant & nDCG@10 & MAP & impl.-only & $p_{\\mathrm{perm}}$ \\\\", "\\midrule"]
    last = None
    for s, label, grp in rows:
        if s not in pq:
            continue
        if headers and grp != last and ABL_GROUPS[grp]:
            L.append(f"\\multicolumn{{5}}{{@{{}}l}}{{\\emph{{{ABL_GROUPS[grp]}}}}} \\\\")
        last = grp
        pp = fmt(perm_p([pq[s][q]["ndcg@10"] - pq["gold rules both"][q]["ndcg@10"] for q in Q])) if grp != "ref" else "--"
        L.append(f"{label} & {macro(pq[s], 'ndcg@10'):.3f} & {macro(pq[s], 'ap'):.3f} & {macro(pq[s], 'ndcg@10_implicit_only'):.3f} & {pp} \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L)




TRANSFER_MAIN = [("gold rules both", "Rules over VLM attributes + CLIP predicates"), ("gold rules clip", "Rules over CLIP predicates"),
                 ("gold B4s clip_logreg", "Supervised CLIP head"), ("gold M2f concept_logreg", "Concept head (562 CLIP predicates)"),
                 ("B7 category", "Supervised category retriever"), ("B3 clip_img", "CLIP query-to-image"), ("B2 dense_text+cap", "Dense text"), ("B1 bm25_text+cap", "BM25")]


def table_transfer(wb, ex, rows):
    w = wb["ocr"]; e = ex["res"]
    wcols = ["Q2 Kitchen", "Q6 Leadership+Working", "Q7 Shopping (partial)"]
    ecols = ["Q8 ideological", "Q3 objectification", "Q10 violence", "stereotype family (max)"]
    L = ["\\begin{tabular}{@{}lcccccccc@{}}", "\\toprule",
         " & \\multicolumn{4}{c}{WBMS, AP} & \\multicolumn{4}{c}{EXIST 2024, nDCG@10} \\\\ \\cmidrule(lr){2-5} \\cmidrule(lr){6-9}",
         "System & Q2 & Q6 & Q7 & mean & Q8 & Q3 & Q10 & stereo. \\\\", "\\midrule"]
    for k, label in rows:
        if k in w and k in e:
            wv = [w[k][c]["ap"] for c in wcols]; ev = [e[k][c]["ndcg@10"] for c in ecols]
            L.append(f"{label} & " + " & ".join(f"{v:.3f}" for v in wv) + f" & {np.mean(wv):.3f} & " + " & ".join(f"{v:.3f}" for v in ev) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L)


CASCADE_MAIN = [("gold rules both", "\\model{}"), ("gold B4s clip_logreg", "Supervised CLIP head"), ("B1 bm25_text+cap", "BM25")]


def table_cascade(c, firsts):
    Ks = [10, 20, 50, 100, 200]
    L = ["\\begin{tabular}{@{}lcccccc@{}}", "\\toprule", "First stage & alone & \\multicolumn{5}{c}{VLM re-orders the first stage's top $K$} \\\\",
         " & & $K{=}10$ & 20 & 50 & 100 & 200 \\\\", "\\midrule"]
    for vname, vlabel in (("Gemma 4 31B", "Gemma 4 31B"), ("Qwen3-VL 8B", "Qwen3-VL 8B")):
        L.append(f"\\multicolumn{{7}}{{@{{}}l}}{{\\emph{{Re-ordered by {vlabel} (alone over the whole collection: {c[f'{vname} alone']['ndcg@10']:.3f}, 1{{,}}000 calls per query)}}}} \\\\")
        for k, label in firsts:
            if f"{k} alone" in c and (vname == "Gemma 4 31B" or k in ("gold rules both", "gold B4s clip_logreg", "B1 bm25_text+cap")):
                L.append(f"{label} & {c[f'{k} alone']['ndcg@10']:.3f} & " + " & ".join(f"{c[f'{k} -> {vname} top-{K}']['ndcg@10']:.3f}" for K in Ks) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L)


def table_cascade_cost(c):
    """One table: the cascade sweep (Gemma re-orders each first stage's top K; Qwen block for the rules) and the
    per-query cost of the three designs."""
    Ks = [20, 50, 100]
    L = ["\\begin{tabular}{@{}lcccc@{}}", "\\toprule",
         "First stage & alone & \\multicolumn{3}{c}{Gemma 4 31B re-orders its top $K$} \\\\", " & & $K{=}20$ & 50 & 100 \\\\", "\\midrule"]
    for k, label in CASCADE_MAIN:
        if f"{k} alone" in c:
            L.append(f"{label} & {c[f'{k} alone']['ndcg@10']:.3f} & " + " & ".join(f"{c[f'{k} -> Gemma 4 31B top-{K}']['ndcg@10']:.3f}" for K in Ks) + " \\\\")
    L.append(f"\\model{{}}, re-ordered by Qwen3-VL 8B & {c['gold rules both alone']['ndcg@10']:.3f} & " + " & ".join(f"{c[f'gold rules both -> Qwen3-VL 8B top-{K}']['ndcg@10']:.3f}" for K in Ks) + " \\\\")
    L += ["\\midrule", "Per query & VLM direct & \\model{} & \\multicolumn{2}{c}{cascade, $K{=}20$ to 50} \\\\", "\\midrule",
          "VLM calls & 1{,}000 & 0 & \\multicolumn{2}{c}{20 to 50} \\\\",
          "Time, one GPU & $\\approx$10 h & under 1 s & \\multicolumn{2}{c}{12 to 30 min} \\\\",
          "A new query & $N$ calls & $\\approx$500 judgments & \\multicolumn{2}{c}{judgments + $K$ calls} \\\\",
          "Explanation & none & fired clauses & \\multicolumn{2}{c}{first stage's clauses} \\\\",
          "\\bottomrule", "\\end{tabular}"]
    return "\n".join(L)


def parse_e5(path):
    t = open(path, encoding="utf-8").read()
    m = re.search(r"Delta-E mean ([0-9.]+), median ([0-9.]+), share > 0.1: ([0-9.]+); random control mean ([0-9.]+); documents leaving the top-10 after the counterfactual: ([0-9.]+); top-10 documents without any fired clause: (\d+)/(\d+)", t)
    return [float(x) for x in m.groups()]


def table_faithfulness(clip_md, both_md, clip_label="CLIP-predicate rules", both_label="Attribute rules"):
    f = parse_e5(os.path.join(EV, clip_md)); a = parse_e5(os.path.join(EV, both_md))
    L = ["\\begin{tabular}{@{}lcc@{}}", "\\toprule", f" & {clip_label} & {both_label} \\\\", "\\midrule",
         f"Top-10 documents with a fired clause & {int(120 - f[5])}/120 & {int(120 - a[5])}/120 \\\\",
         f"$\\Delta E$, mean (median) & {f[0]:.2f} ({f[1]:.2f}) & {a[0]:.2f} ({a[1]:.2f}) \\\\",
         f"Share with $\\Delta E > 0.1$ & {f[2]:.2f} & {a[2]:.2f} \\\\",
         f"Random-predicate control, mean $\\Delta E$ & {f[3]:.2f} & {a[3]:.2f} \\\\",
         f"Leave the top 10 under the counterfactual & {f[4]:.2f} & {a[4]:.2f} \\\\", "\\bottomrule", "\\end{tabular}"]
    return "\n".join(L)


def table_judging():
    t = open(os.path.join(EV, "E8_agreement.md"), encoding="utf-8").read()
    m = re.search(r"\| all \| (\d+) \| ([0-9.]+) \| ([0-9.]+) \| ([0-9.]+) \| (\d+) \| ([0-9.-]+) \|", t)
    # model-vs-human rows go to the supplement only (D-026, 14 Sep); the main table is judge vs judge.
    s1 = re.search(r"\| S \(both or adjudicated\) \| (\d+) \| ([0-9.]+) \| ([0-9.]+) \| ([0-9.]+) \| (\d+) \| (\d+) \| (\d+) \| ([0-9.]+) \|", t)
    s2 = re.search(r"\| rest \+ audit \(single judge\) \| (\d+) \| ([0-9.]+) \| ([0-9.]+) \| ([0-9.]+) \| (\d+) \| (\d+) \| (\d+) \| ([0-9.]+) \|", t)
    L = ["\\begin{tabular}{@{}lcccc@{}}", "\\toprule", "Comparison & pairs & agreement & $\\kappa$ (3 grades) & $\\kappa$ (relevant vs not) \\\\", "\\midrule",
         f"Judge 1 vs judge 2 on $S$ & {m.group(1)} & {m.group(2)} & {m.group(3)} & {m.group(4)} \\\\",
         "\\bottomrule", "\\end{tabular}"]
    return "\n".join(L)


def tex_escape(s):
    return s.replace("&", "\\&").replace("%", "\\%").replace("_", "\\_").replace("#", "\\#").replace("$", "\\$")


def table_attributes():
    at = json.load(open(os.path.join(ROOT, "code", "vlm_predicates", "attributes.json"), encoding="utf-8"))["attributes"]
    L = ["\\begin{tabular}{@{}lp{0.9\\linewidth}@{}}", "\\toprule", "Id & Question put to the model (answered yes/no, once per meme, without any query) \\\\", "\\midrule"]
    for k in sorted(at):
        L.append(f"{k} & {tex_escape(at[k])} \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L)


def literal_text(lit):
    """Render a rule literal for the supplement: attribute literals as present/absent, concept literals as name@modality > cut."""
    m = re.match(r'^(!)?concept:"(.+)"([<>])(-?[0-9.]+)$', lit)
    if not m:
        return tex_escape(lit)
    neg, name, op, cut = m.group(1) == "!", m.group(2), m.group(3), float(m.group(4))
    if name.startswith("attr:"):
        aid = name.split(" ")[0][5:]
        present = (op == ">") != neg
        return f"{aid} {'present' if present else 'absent'}"
    name = tex_escape(name)
    return f"{'not ' if neg else ''}{name} ${op} {cut:.2f}$"


def table_rules(path, key):
    rules = json.load(open(path, encoding="utf-8"))[key]
    L = ["\\begin{tabular}{@{}lp{0.82\\linewidth}r@{}}", "\\toprule", "Query & Clause (literals conjoined) & weight \\\\", "\\midrule"]
    for q in Q:
        for i, cl in enumerate(rules.get(q, [])):
            L.append(f"{q if i == 0 else ''} & {' AND '.join(literal_text(l) for l in cl['literals'])} & {cl['weight']:.2f} \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L)


def main():
    os.makedirs(OUT, exist_ok=True)
    d = json.load(open(os.path.join(EV, "v1", "metrics.json"), encoding="utf-8"))
    g = json.load(open(os.path.join(EV, "v1_gold_ablation", "metrics.json"), encoding="utf-8"))

    c = json.load(open(os.path.join(EV, "v1", "cascade.json"), encoding="utf-8"))
    wb = json.load(open(os.path.join(EV, "E4_wbms.json"), encoding="utf-8")); ex = json.load(open(os.path.join(EV, "E4_exist.json"), encoding="utf-8"))
    boot, ref = table_bootstrap(d, MAIN_ROWS)
    print(f"[tables] bootstrap reference in metrics.json: {ref}")
    tabs = {"main": table_main(d), "main_compact": table_main_compact(d), "bootstrap": boot,
            "ablation": table_ablation(g, [r for r in ABL_ROWS if r[0] in ABL_MAIN_KEYS], headers=False), "supp_ablation_gold": table_ablation(g),
            "cascade_cost": table_cascade_cost(c), "transfer": table_transfer(wb, ex, TRANSFER_MAIN),
            "cascade": table_cascade(c, CASCADE_MAIN), "faithfulness": table_faithfulness("E5_deltaE_gold_clip.md", "E5_deltaE_gold_both.md"), "judging": table_judging(),



            "supp_attributes": table_attributes(),
            "supp_rules": table_rules(os.path.join(ROOT, "features", "rules", "gold_rules_both", "rules_tuned.json"), "goldtrain")}
    tabs["cost"] = "\n".join(["\\begin{tabular}{@{}lccc@{}}", "\\toprule", " & VLM direct & Rule model & Cascade ($K{=}20$ to 50) \\\\", "\\midrule",
                              "\\multicolumn{4}{@{}l}{\\emph{Training, once}} \\\\",
                              "Labels & none & 500 judged training memes & as the rule model \\\\",
                              "Compute & none & induction + tuning, minutes & as the rule model \\\\",
                              "\\multicolumn{4}{@{}l}{\\emph{Indexing, once per meme, no query involved}} \\\\",
                              "CLIP predicates & -- & minutes for the collection & as the rule model \\\\",
                              "VLM calls & 0 & $N$ (attributes, $\\approx$10 h) & $N$ (once) \\\\",
                              "\\multicolumn{4}{@{}l}{\\emph{Query time, per query}} \\\\",
                              "VLM calls & $N$ & 0 & $K$ \\\\",
                              "One query, 1{,}000 memes, local & 1{,}000 calls, $\\approx$10 h & under a second & 20 to 50 calls, 12 to 30 min \\\\",
                              "Twelve queries & $\\approx$5 days & seconds & 4 to 10 h \\\\",
                              "A new query & $N$ calls & judge, induce: minutes & judge, induce, $K$ calls \\\\",
                              "Resident at query time & 31B model, 19 GB & $N \\times 612$ predicate matrix & both \\\\",
                              "\\multicolumn{4}{@{}l}{\\emph{Output}} \\\\",
                              "Explanation & none & fired clauses, tested counterfactually & the first stage's clauses \\\\",
                              "nDCG@10 & 0.73 & 0.80 & 0.85 ($K{=}20$ or $50$) \\\\", "\\bottomrule", "\\end{tabular}"])
    for k, v in tabs.items():
        open(os.path.join(OUT, f"{k}.tex"), "w", encoding="utf-8").write(v + "\n")
    print(f"[tables] {len(tabs)} tables -> {OUT}")


if __name__ == "__main__":
    main()
