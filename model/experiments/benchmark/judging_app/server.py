"""Local judging server. Standard library only; binds to 127.0.0.1.

    python benchmark/judging_app/server.py --assignments benchmark/assignments/pilot.jsonl

Then open http://127.0.0.1:8765/ in a browser.

What it does
  - serves index.html, meme images from the MAMI test folder, and a small JSON API
  - hands each judge their assignments for a chosen query and mode, in stored order,
    skipping pairs already judged (resume-safe)
  - appends every submission to benchmark/judgments/<judge>.jsonl with a server
    timestamp; nothing is ever edited or deleted; the latest record per
    (judge, query, file_name, mode) is the one that counts
  - in adjudicate mode returns both judges' blind answers for the pair
"""
import argparse
import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))

STATE = {}


def load_jsonl(path):
    if not path or not os.path.isfile(path):
        return []
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def load_state(a):
    pool = {m["file_name"]: m for m in load_jsonl(a.pool)}
    queries = json.load(open(a.queries, encoding="utf-8"))["queries"]
    assignments = load_jsonl(a.assignments)
    ex_path = os.path.join(ROOT, "benchmark", "explain_study", "pairs.jsonl")
    explain = load_jsonl(ex_path) if os.path.isfile(ex_path) else []
    STATE.update(explain=explain, explain_dir=os.path.join(ROOT, "benchmark", "explain_study"),
                 pool=pool, queries=queries, qmap={q["id"]: q for q in queries},
                 assignments=assignments, judgments_dir=a.judgments_dir,
                 images_root=a.images_root, guideline_version=a.guideline_version)
    os.makedirs(a.judgments_dir, exist_ok=True)


def latest_judgments():
    latest = {}
    d = STATE["judgments_dir"]
    for fn in sorted(os.listdir(d)):
        if fn.endswith(".jsonl"):
            for r in load_jsonl(os.path.join(d, fn)):
                latest[(r["judge"], r["query"], r["file_name"], r["mode"])] = r
    return latest


def blocks_for(judge):
    """Available (query, mode) blocks for a judge with progress counts."""
    latest = latest_judgments()
    out = {}
    for r in STATE["assignments"]:
        if r["judge"] != judge:
            continue
        k = (r.get("block", ""), r["query"], r["mode"])
        o = out.setdefault(k, {"query": r["query"], "mode": r["mode"], "total": 0, "done": 0,
                               "block": r.get("block", "")})
        o["total"] += 1
        if (judge, r["query"], r["file_name"], r["mode"]) in latest:
            o["done"] += 1
    mode_rank = {"blind": 0, "adjudicate": 2}
    block_rank = {"pilot": 0, "S": 1, "rest_blind": 2, "audit": 3, "adjudicate": 4}
    return sorted(out.values(), key=lambda o: (block_rank.get(o["block"], 9), mode_rank.get(o["mode"], 9), int(o["query"][1:])))


def item_payload(judge, r, pos, total, latest):
    m = STATE["pool"][r["file_name"]]
    q = STATE["qmap"][r["query"]]
    payload = {"judge": judge, "query": q, "mode": r["mode"], "pos": pos, "total": total,
               "file_name": r["file_name"], "text": m["text"],
               "image": f"/img/{r['file_name']}",
               "existing": latest.get((judge, r["query"], r["file_name"], r["mode"])),
               "suggestion": None, "prior": None,
               "shown_at": time.time()}
    if r["mode"] == "adjudicate":
        payload["prior"] = {j: latest.get((j, r["query"], r["file_name"], "blind"))
                            for j in ("J1", "J2")}
    return payload


def sequence(judge, query, mode, block=None):
    rows = [r for r in STATE["assignments"]
            if r["judge"] == judge and r["query"] == query and r["mode"] == mode
            and (block is None or r.get("block", "") == block)]
    rows.sort(key=lambda r: r["order"])
    return rows


class H(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):   # quiet
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _file(self, path, ctype):
        if not os.path.isfile(path):
            self.send_response(404); self.end_headers(); return
        data = open(path, "rb").read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        qs = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == "/":
            return self._file(os.path.join(HERE, "index.html"), "text/html; charset=utf-8")
        if u.path.startswith("/img/"):
            fn = os.path.basename(u.path[5:])
            if fn not in STATE["pool"]:
                self.send_response(404); self.end_headers(); return
            return self._file(os.path.join(STATE["images_root"], fn), "image/jpeg")
        if u.path == "/explain":
            return self._file(os.path.join(HERE, "explain.html"), "text/html; charset=utf-8")
        if u.path == "/api/explain/item":
            judge = qs.get("judge", "")
            seq = STATE["explain"]
            if not seq:
                return self._json({"error": "no explanation study pairs; run code/eval/build_explain_study.py"}, 404)
            latest = {}
            ap_ = os.path.join(STATE["explain_dir"], f"answers_{judge}.jsonl")
            if os.path.isfile(ap_):
                for r in load_jsonl(ap_):
                    latest[(r["query"], r["file_name"])] = r
            if "pos" in qs:
                pos = max(0, min(len(seq) - 1, int(qs["pos"])))
            else:
                undone = [i for i, r in enumerate(seq) if (r["query"], r["file_name"]) not in latest]
                if not undone:
                    return self._json({"done": True, "total": len(seq)})
                pos = undone[0]
            r = seq[pos]; q = STATE["qmap"][r["query"]]
            return self._json({"judge": judge, "pos": pos, "total": len(seq), "order": r["order"], "file_name": r["file_name"],
                               "text": r["text"], "image": f"/img/{r['file_name']}", "clauses": r["clauses"],
                               "query": {"id": q["id"], "text": q["text"], "card": f"2: {q.get('two', '')}  |  1: {q.get('one', '')}  |  0: {q.get('not', '')}"},
                               "existing": latest.get((r["query"], r["file_name"]))})
        if u.path == "/api/blocks":
            return self._json({"judge": qs.get("judge"), "blocks": blocks_for(qs.get("judge", "")),
                               "guideline_version": STATE["guideline_version"]})
        if u.path == "/api/item":
            judge, query, mode = qs.get("judge"), qs.get("query"), qs.get("mode")
            seq = sequence(judge, query, mode, qs.get("block") or None)
            latest = latest_judgments()
            if not seq:
                return self._json({"error": "no assignments for this block"}, 404)
            if "pos" in qs:
                pos = max(0, min(len(seq) - 1, int(qs["pos"])))
            else:   # first undone, else the last item
                undone = [i for i, r in enumerate(seq)
                          if (judge, query, r["file_name"], mode) not in latest]
                if not undone:
                    return self._json({"done": True, "total": len(seq)})
                pos = undone[0]
            return self._json(item_payload(judge, seq[pos], pos, len(seq), latest))
        self.send_response(404); self.end_headers()

    def do_POST(self):
        u = urlparse(self.path)
        if u.path == "/api/explain/submit":
            n = int(self.headers.get("Content-Length", "0"))
            r = json.loads(self.rfile.read(n).decode("utf-8"))
            if any(k not in r for k in ("judge", "query", "file_name", "q1", "q2", "q3")) or any(r[k] not in ("yes", "no") for k in ("q1", "q2", "q3")):
                return self._json({"error": "judge, query, file_name and yes/no answers q1..q3 required"}, 400)
            os.makedirs(STATE["explain_dir"], exist_ok=True)
            with open(os.path.join(STATE["explain_dir"], f"answers_{r['judge']}.jsonl"), "a", encoding="utf-8") as fh:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
            return self._json({"ok": True})
        if u.path != "/api/submit":
            self.send_response(404); self.end_headers(); return
        n = int(self.headers.get("Content-Length", "0"))
        r = json.loads(self.rfile.read(n).decode("utf-8"))
        required = ["judge", "query", "file_name", "mode", "grade"]
        if any(k not in r for k in required):
            return self._json({"error": f"missing one of {required}"}, 400)
        if r["grade"] not in (0, 1, 2):
            return self._json({"error": "grade must be 0, 1 or 2"}, 400)
        if r["grade"] > 0 and r.get("explicitness") not in ("explicit", "implicit"):
            return self._json({"error": "explicitness required for grade 1 or 2"}, 400)
        if r["grade"] == 0:
            r["explicitness"] = None
        r["submitted_at"] = time.time()
        r["guideline_version"] = STATE["guideline_version"]
        path = os.path.join(STATE["judgments_dir"], f"{r['judge']}.jsonl")
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        return self._json({"ok": True})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assignments", required=True)
    ap.add_argument("--pool", default=os.path.join(ROOT, "benchmark", "pool.jsonl"))
    ap.add_argument("--queries", default=os.path.join(ROOT, "benchmark", "queries.json"))

    ap.add_argument("--judgments-dir", default=os.path.join(ROOT, "benchmark", "judgments"))
    ap.add_argument("--images-root", default=os.path.join(ROOT, "external", "dataset", "MAMI", "test"))
    ap.add_argument("--guideline-version", default="v1-draft-2026-09-06")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="127.0.0.1",
                    help="127.0.0.1 = this machine only (default); 0.0.0.0 = reachable on the local network")
    a = ap.parse_args()
    load_state(a)

    print(f"pool {len(STATE['pool'])} memes | assignments {len(STATE['assignments'])} | "
          f"judgments -> {a.judgments_dir}")
    srv = ThreadingHTTPServer((a.host, a.port), H)
    shown_host = "127.0.0.1" if a.host == "127.0.0.1" else "<LAN address of this machine>"
    print(f"judging page: http://{shown_host}:{a.port}/   (Ctrl+C to stop)")
    sys.stdout.flush()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
