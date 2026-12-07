"""Build and load qrels for the MAMI test collection.

    python code/eval/qrels.py human           -> benchmark/qrels/qrels_human.jsonl    (blind human judgments, current state)
    python code/eval/qrels.py human --freeze v1  -> benchmark/qrels/qrels_v1.jsonl   (only when complete; refuses otherwise)

Human qrels, one record per (query, file_name) over the 1,000-meme pool:
  source "both"        S pair, J1 and J2 agree on the grade (explicitness: agreed, else the adjudicator's, else J1's)
  source "adjudicated" S pair, J1 and J2 disagree, J3 decided (mode "adjudicate")
  source "single"      rest or audit pair judged blind by one judge
  source "default"     non-misogynous meme outside the judged candidate pairs: grade 0
  source "pending"     planned pair not yet judged (or S disagreement without adjudication): omitted from the file,
                       counted in the coverage report; an evaluation on a file with pending pairs is a dry run.
Every record carries query, file_name, grade (0/1/2), explicitness (explicit/implicit/null), source, block, judges.
Only blind and adjudicate records are read.
"""
import argparse
import json
import os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
QRELS_DIR = os.path.join(ROOT, "benchmark", "qrels")
QUERIES = [f"Q{i}" for i in range(1, 13)]


def load_pool():
    return [json.loads(l) for l in open(os.path.join(ROOT, "benchmark", "pool.jsonl"), encoding="utf-8") if l.strip()]


def load_qrels(path):
    """-> grades {(id, query): grade}, expl {(id, query): 'explicit'|'implicit'|None}, meta {(id, query): record}. ids are 'test/<file>'."""
    grades, expl, meta = {}, {}, {}
    for l in open(path, encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            k = (f"test/{r['file_name']}", r["query"])
            grades[k] = int(r["grade"]); expl[k] = r.get("explicitness"); meta[k] = r
    return grades, expl, meta


def build_human():
    plan = [json.loads(l) for l in open(os.path.join(ROOT, "benchmark", "assignments", "main.jsonl"), encoding="utf-8") if l.strip()]
    latest = {}
    jd = os.path.join(ROOT, "benchmark", "judgments")
    for fn in sorted(os.listdir(jd)):
        if fn.endswith(".jsonl"):
            for l in open(os.path.join(jd, fn), encoding="utf-8"):
                if l.strip():
                    r = json.loads(l)
                    latest[(r["judge"], r["query"], r["file_name"], r["mode"])] = r
    by_pair = defaultdict(dict)                      # (query, file) -> {judge: record}   (blind only)
    block_of = {}
    for a in plan:
        if a["mode"] != "blind":
            continue                                 # adjudicate rows (J3) are read from `latest` below, never as a block
        block_of[(a["query"], a["file_name"])] = a["block"]
        r = latest.get((a["judge"], a["query"], a["file_name"], "blind"))
        if r is not None:
            by_pair[(a["query"], a["file_name"])][a["judge"]] = r
    adj = {(k[1], k[2]): v for k, v in latest.items() if k[3] == "adjudicate"}

    pool = load_pool()
    out, pending = [], Counter()
    for m in pool:
        for q in QUERIES:
            key = (q, m["file_name"])
            block = block_of.get(key)
            rec = {"query": q, "file_name": m["file_name"], "block": block}
            if block is None:                        # non-misogynous meme outside the judged candidate pairs
                out.append({**rec, "grade": 0, "explicitness": None, "source": "default", "judges": []}); continue
            js = by_pair.get(key, {})
            if block == "S":
                if len(js) < 2:
                    pending[block] += 1; continue
                g1, g2 = js["J1"]["grade"], js["J2"]["grade"]
                e1, e2 = js["J1"]["explicitness"], js["J2"]["explicitness"]
                if g1 == g2 and (g1 == 0 or e1 == e2):
                    out.append({**rec, "grade": g1, "explicitness": e1 if g1 >= 1 else None, "source": "both", "judges": ["J1", "J2"]})
                elif g1 == g2 and key in adj:        # grade agreed, explicitness adjudicated
                    a = adj[key]
                    out.append({**rec, "grade": g1, "explicitness": a["explicitness"], "source": "adjudicated", "judges": ["J1", "J2", a["judge"]]})
                elif g1 == g2:
                    pending["S_explicitness_disagree"] += 1
                elif key in adj:
                    a = adj[key]
                    out.append({**rec, "grade": a["grade"], "explicitness": a["explicitness"] if a["grade"] >= 1 else None,
                                "source": "adjudicated", "judges": ["J1", "J2", a["judge"]]})
                else:
                    pending["S_disagree"] += 1
            else:
                if not js:
                    pending[block] += 1; continue
                j, r = next(iter(js.items()))
                out.append({**rec, "grade": r["grade"], "explicitness": r["explicitness"] if r["grade"] >= 1 else None, "source": "single", "judges": [j]})
    return out, pending


def report(recs, pending):
    src = Counter(r["source"] for r in recs)
    L = [f"records {len(recs)}; by source {dict(src)}; pending {dict(pending)} (total {sum(pending.values())})"]
    for q in QUERIES:
        rs = [r for r in recs if r["query"] == q]
        rel = [r for r in rs if r["grade"] >= 1]
        L.append(f"  {q}: judged {len(rs)}, relevant {len(rel)} (grade 2: {sum(r['grade'] == 2 for r in rel)}, "
                 f"implicit {sum(r['explicitness'] == 'implicit' for r in rel)})")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["human"])
    ap.add_argument("--freeze", default=None, help="write qrels_<name>.jsonl; refused if any pair is pending")
    a = ap.parse_args()
    os.makedirs(QRELS_DIR, exist_ok=True)
    recs, pending = build_human()
    out = os.path.join(QRELS_DIR, f"qrels_{a.freeze}.jsonl" if a.freeze else "qrels_human.jsonl")
    if a.freeze and sum(pending.values()):
        raise SystemExit(f"refusing to freeze: {sum(pending.values())} pending pairs\n" + report(recs, pending))
    with open(out, "w", encoding="utf-8") as fh:
        for r in recs:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"[qrels] {out}\n" + report(recs, pending))


if __name__ == "__main__":
    main()


def train_labels_latest():
    """Human grades on the training split as {("train/<file>", query): grade}: the latest blind row per pair from
    benchmark/judgments_train/ when the per-judge files are present, otherwise the merged benchmark/qrels/qrels_train.jsonl
    (the released form, one row per judged pair with the same latest grade)."""
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    jd = os.path.join(root, "benchmark", "judgments_train"); latest = {}
    if os.path.isdir(jd) and any(f.endswith(".jsonl") for f in os.listdir(jd)):
        for fn in sorted(os.listdir(jd)):
            if fn.endswith(".jsonl"):
                for l in open(os.path.join(jd, fn), encoding="utf-8"):
                    if l.strip():
                        r = json.loads(l)
                        if r["mode"] == "blind":
                            latest[(f"train/{r['file_name']}", r["query"])] = int(r["grade"])
        return latest
    for l in open(os.path.join(root, "benchmark", "qrels", "qrels_train.jsonl"), encoding="utf-8"):
        if l.strip():
            r = json.loads(l); latest[(f"train/{r['file_name']}", r["query"])] = int(r["grade"])
    return latest

