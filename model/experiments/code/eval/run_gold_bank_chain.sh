#!/usr/bin/env bash
# Mine the concept bank with the human training judgments as the twelve query mining classes, then train
# and evaluate every system on that vocabulary. Run from the repository root; about 1 to 2 h on the CPU.
# CUDA is hidden so that the Gemma prompt-sensitivity run keeps the GPU; CLIP text encoding of the
# mined phrases and prompts, and the rule tuning, are small enough for the CPU.
set -u
cd "$(dirname "$0")/../.." || exit 1
export HF_HUB_OFFLINE=1
export BANK_TAG=mami_l14g_k200
export CUDA_VISIBLE_DEVICES=""
LOG=results/derived/eval/rerun_gold_bank.log
step() { echo "== $1  $(date '+%H:%M:%S')" | tee -a "$LOG"; }

step "bank: mine with gold query labels"
python code/bank/build_bank.py --query-aligned --labels gold --ks 200 --prefix mami_l14g >> "$LOG" 2>&1; echo "bank exit $?" | tee -a "$LOG"
python code/bank/frames_collection.py exist --tag mami_l14g_k200 --text-field u_text_norm >> "$LOG" 2>&1; echo "exist frame exit $?" | tee -a "$LOG"

step "attr_rules goldtrain both (report + transfer)"
python code/model/attr_rules.py --labels goldtrain --features both --apply wbms_ocr,exist >> "$LOG" 2>&1; echo "attr_rules exit $?" | tee -a "$LOG"

step "gold_systems (all systems, transfer collections)"
python code/model/gold_systems.py >> "$LOG" 2>&1; echo "gold_systems exit $?" | tee -a "$LOG"

step "gold 5-fold CV rows"
python code/eval/e7_human_induction.py --folds 5 --min-support 5 --features both --tag _gold_both >> "$LOG" 2>&1; echo "cv exit $?" | tee -a "$LOG"

step "evaluation chain"
bash code/eval/run_gold_chain.sh >> "$LOG" 2>&1; echo "eval chain exit $?" | tee -a "$LOG"

step "tables, figures, explanation-study pairs"
python code/paper/make_tables.py >> "$LOG" 2>&1; echo "tables exit $?" | tee -a "$LOG"
python code/paper/make_figures.py >> "$LOG" 2>&1; echo "figures exit $?" | tee -a "$LOG"
python code/eval/build_explain_study.py --pairs E5_pairs_gold_both.jsonl >> "$LOG" 2>&1; echo "explain pairs exit $?" | tee -a "$LOG"
step "gold bank chain done"
