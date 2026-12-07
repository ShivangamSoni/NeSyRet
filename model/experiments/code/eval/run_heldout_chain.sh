#!/usr/bin/env bash
# P3: wait for the held-out bank (mami_l14h_k200), then run the unseen-clause experiment. Detached; CPU only.
cd "$(dirname "$0")/../.." || exit 1
export HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=""
LOG=results/derived/eval/rerun_heldout.log
echo "start $(date)" >> "$LOG"
until [ -f features/concepts/mami_l14h_k200/mami_test.npz ] && [ -f features/concepts/mami_l14h_k200/mami_train.npz ] && grep -q "wrote" results/derived/eval/rerun_bank_heldout.log; do sleep 30; done
echo "bank ready $(date)" >> "$LOG"
BANK_TAG=mami_l14h_k200 python code/model/heldout_clauses.py >> "$LOG" 2>&1; echo "heldout exit $?" >> "$LOG"
echo "heldout chain done $(date)" >> "$LOG"
