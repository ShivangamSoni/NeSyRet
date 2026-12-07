# Judging page

A local page for relevance judging. Standard library only; runs on this machine; nothing leaves it.

## Start

From the `ecir2027/` folder:

```bash
python benchmark/judging_app/server.py --assignments benchmark/assignments/pilot.jsonl
```

Then open http://127.0.0.1:8765/ in any browser. For the main judging, point `--assignments` at `S.jsonl`, `audit.jsonl` or `adjudicate.jsonl` as the plan advances.

## Judging

1. Pick your judge id (J1, J2; J3 is the adjudicator) and click *Show my blocks*. Blind blocks are listed first; do them first.
2. Click a block. The page shows one meme at a time: image, transcription, the query, and the query card on request.
3. Grade **0**, **1** or **2**. For 1 or 2, choose **explicit** or **implicit** (the text-only test in the guideline, §6).
4. Flag anything you want the adjudicator to see; a note field appears.
5. *Save and next*. The page advances and resumes where you left off if you close it.

Keyboard: `0` `1` `2` grade, `E` `I` explicitness, `F` flag, `C` query card, `Enter` save and next, `Backspace` previous. Saving a pair again replaces the earlier answer; both are kept in the log.

The header timer turns red at 45 minutes; a banner at 90 minutes asks you to stop.

## Files

- `benchmark/pool.jsonl`: the 1,000 MAMI test memes with transcriptions and labels (built by `code/build_pool.py`).
- `benchmark/queries.json`: query texts and cards shown on the page.
- `benchmark/assignments/*.jsonl`: who judges what, in which mode and order (the judging plan).
- `benchmark/judgments/<judge>.jsonl`: append-only log, one line per save, with grade, explicitness, flag, note, per-click timestamps and the server timestamp. Never edit these files.

## Smoke test

Run with a throwaway folder so the real log stays clean:

```bash
python benchmark/judging_app/server.py --assignments benchmark/assignments/pilot.jsonl --judgments-dir /tmp/judging_smoke
```
