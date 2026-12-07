#!/usr/bin/env bash
# Evaluate every system on the human judgments.
# Run from the repository root after code/model/gold_systems.py and attr_rules.py --labels goldtrain --features attr.
set -u
export HF_HUB_OFFLINE=1
S=results/raw/scores/mami_test
Q=benchmark/qrels/qrels_v1.jsonl
G_BOTH="gold rules both=$S/gold_rules_both.npz"
G_CLIP="gold rules clip=$S/gold_rules_clip.npz"
G_ATTR="gold rules attr=$S/attr_rules_goldtrain_attr.npz"
G_B4S="gold B4s clip_logreg=$S/gold_B4s_clip_logreg.npz"
G_M2F="gold M2f concept_logreg=$S/gold_M2f_concept_logreg.npz"
G_HEAD="gold attr head=$S/gold_attr_head.npz"
S_GCV="attr rules, gold-CV=$S/cv_both_gold_both_rules_tuned.npz"
S_HCV="attr head, gold-CV=$S/cv_both_gold_both_M2f_concept_head_head.npz"

echo "== E1/E2 (tag v1, reference = gold rules clip)"
python code/eval/run_eval.py --qrels $Q --tag v1 --ref "gold rules clip" --extra "$G_BOTH" "$G_CLIP" "$G_ATTR" "$G_B4S" "$G_M2F" "$G_HEAD" "$S_GCV" "$S_HCV" > results/derived/eval/rerun_E1_gold.log 2>&1; echo "E1 exit $?"

echo "== ablation (tag v1_gold_ablation, reference = gold rules both)"
V=""
for n in "rules both greedy" "rules both hard" "rules both unbounded" "rules both 3x3" "rules both 8x4" "rules both bank_only" "rules both prompts_only" "rules both random" "rules both max_modality" "rules both prompts_A" "rules both prompts_B" "rules both prompts_author" "rules clip greedy" "rules clip hard"; do
  f=$(python -c "import sys;print('gold_'+sys.argv[1].replace(' ','_'))" "$n")
  V="$V|gold $n=$S/$f.npz"
done
V="$V|gold fusion=$S/gold_fusion_a0.8.npz"          # the extra's name may not contain "=" (run_eval splits on the first one)
IFS='|' read -r -a VARR <<< "${V#|}"
python code/eval/run_eval.py --qrels $Q --tag v1_gold_ablation --ref "gold rules both" --extra "$G_BOTH" "$G_CLIP" "$G_ATTR" "$G_HEAD" "$G_B4S" "$G_M2F" "$S_GCV" "${VARR[@]}" > results/derived/eval/rerun_E3_gold.log 2>&1; echo "E3 exit $?"

echo "== cascade"
python code/eval/cascade.py --qrels $Q --tag v1 --extra "$G_BOTH" "$G_CLIP" "$G_B4S" "$G_M2F" > results/derived/eval/rerun_cascade_gold.log 2>&1; echo "cascade exit $?"

echo "== transfer"
W=results/raw/scores/wbms_ocr; E=results/raw/scores/exist
python code/eval/e4_wbms.py --extra "gold rules both=$W/gold_rules_both.npz" "gold rules clip=$W/gold_rules_clip.npz" "gold B4s clip_logreg=$W/gold_B4s_clip_logreg.npz" "gold M2f concept_logreg=$W/gold_M2f_concept_logreg.npz" "gold attr head=$W/gold_attr_head.npz" > results/derived/eval/rerun_e4w_gold.log 2>&1; echo "wbms exit $?"
python code/eval/e4_exist.py --extra "gold rules both=$E/gold_rules_both.npz" "gold rules clip=$E/gold_rules_clip.npz" "gold B4s clip_logreg=$E/gold_B4s_clip_logreg.npz" "gold M2f concept_logreg=$E/gold_M2f_concept_logreg.npz" "gold attr head=$E/gold_attr_head.npz" > results/derived/eval/rerun_e4e_gold.log 2>&1; echo "exist exit $?"

echo "== faithfulness, audit, error cases"
python code/eval/e5_deltae.py --rules features/rules/gold_rules_clip/rules_tuned.json --key goldtrain --features clip --tag _gold_clip > results/derived/eval/rerun_e5_gold_clip.log 2>&1; echo "e5 clip exit $?"
python code/eval/e5_deltae.py --rules features/rules/gold_rules_both/rules_tuned.json --key goldtrain --features both --tag _gold_both > results/derived/eval/rerun_e5_gold_both.log 2>&1; echo "e5 both exit $?"
python code/eval/rule_audit.py --rules features/rules/gold_rules_clip/rules_tuned.json --key goldtrain --features clip --tag _gold_clip > results/derived/eval/rerun_audit_gold_clip.log 2>&1; echo "audit clip exit $?"
python code/eval/rule_audit.py --rules features/rules/gold_rules_both/rules_tuned.json --key goldtrain --features both --tag _gold_both > results/derived/eval/rerun_audit_gold_both.log 2>&1; echo "audit both exit $?"
python code/eval/e7_cases.py --qrels $Q --ref "gold rules both" --neural "gold B4s clip_logreg" --extra "$G_BOTH" "$G_B4S" --out E7_cases_gold.md > results/derived/eval/rerun_e7_gold.log 2>&1; echo "e7 exit $?"
echo "== chain done"
