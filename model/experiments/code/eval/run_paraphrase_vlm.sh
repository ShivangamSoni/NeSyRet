#!/usr/bin/env bash
# D-028 VLM counterpart (14 Sep): the direct Gemma ranking with the twelve definitions replaced by each writer's
# analyst-register paraphrases, original prompt wording otherwise, over the pooled subset
# benchmark/paraphrase_pool/pool_ids.txt (472 memes; about 4.6 h per set at 35 s per call). Resumable.
cd "$(dirname "$0")/../.." || exit 1
export HF_HUB_OFFLINE=1
export OLLAMA_URL=http://127.0.0.1:11435
LOG=results/raw/vlm_gemma4_31b_paraphrase_run.log
echo "start $(date)" >> "$LOG"
for W in W1 W2; do
  python code/baselines/vlm_rerank.py test --model gemma4:31b --no-think --num-ctx 8192 \
      --definitions benchmark/paraphrase_pool/definitions_${W}_analyst.json --ids benchmark/paraphrase_pool/pool_ids.txt \
      --suffix defs_${W}_analyst >> "$LOG" 2>&1; echo "$W exit $?" >> "$LOG"
  python code/baselines/vlm_rerank.py test --model gemma4:31b --no-think --num-ctx 8192 --num-predict 6000 \
      --definitions benchmark/paraphrase_pool/definitions_${W}_analyst.json --ids benchmark/paraphrase_pool/pool_ids.txt \
      --suffix defs_${W}_analyst >> "$LOG" 2>&1; echo "$W retry exit $?" >> "$LOG"
done
echo "paraphrase vlm chain done $(date)" >> "$LOG"
