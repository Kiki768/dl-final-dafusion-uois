# r25 (12/14 ~16:30 Taipei) - train on the paper's own data (UOAIS-Sim). EXPLORATORY, dev only, written before any r25 run exists

Owner approved 12/14 (chat: "好", after the weakness review). Proposed by Claude; Codex review requested in parallel (notes/codex_r25_review_1214.md).

## Why
Weakness 1 of the current write-up: our baseline A (TOD-trained) scores OCID-dev OF 80.76 while the paper reports OCID OF 92.1.
Two questions only these runs can answer:
- Q1 (data gap): how much of the gap comes from the training set? -> UA vs A, same seed.
- Q2 (transfer): does our change still help when trained on the paper's data? -> ULDResCP vs UA, same seed.

## Runs (4, 20k standard schedule: batch 2, lr 1e-4 cosine, warmup 1000, AMP; same as every TOD run)
- UA_s11, ULDResCP_s11 on w1; UA_s22, ULDResCP_s22 on w2. Inserted right after ValidGate_s33 (w1) / ValidGate_s44 (w2), i.e. after the r24 inputs, before r23.
- Flags: identical to the A_s11 / LDResCP_s11 queue lines, plus one override `DATASETS.TRAIN ("uoais_sim_train",)`.
  The TOD config already inherits the upstream UOAIS-Sim stage-1 recipe (dafusion_rgbd_tod_swinT.yaml -> dafusion_rgbd_uoais_stage1.yaml), so this is the only change.
- Data: authors' UOAIS-Sim zip (39,083,785,456 bytes, 116,918 entries), extracted to /opt/uoisl/uoais_sim/UOAIS-Sim, linked as $DAFUSION_DATASETS/UOAIS-Sim. Train split only; uoais_sim_val unused.
- Checkpoint rule unchanged: TOD-val OF picks model_0014999 vs model_final, tie -> earlier. (TOD-val is out-of-domain for these runs; stated with every number.)
- r23 makes room from its tail per its own rule (LCP80 -> LRGB50 -> FusedResCP -> LCP); deadline_guard drops unstarted lines at 12/17 18:00.

## Reading rules (OCID-dev only, same-seed differences, unrounded; every cell reported, missing = missing)
- Q1: report UA - A for OF / BF / P75 / merge per seed. Say "the training data explains most of the gap to the paper" only if UA - A OF > 0 on both seeds
  AND mean(UA) OF closes at least half of the 11.3-point gap (A mean 80.76 -> 92.1). Otherwise state what was measured.
  Always add: not the paper's setting (Swin-T vs Swin-L, 40k vs 600k samples, our dev split and evaluator, no paper post-processing), so UA is not a reproduction of 92.1.
- Q2: say "our change also helps on the paper's data" only if ULDResCP - UA has OF > 0, BF > 0 and merge < 0 on both seeds; otherwise list which differences hold.
- Two seeds only: screen-level evidence, written as such.
- No sealed, OSD or TOD-test evaluation of any r25 run. No r25 result changes the final model (R15 / r24) or any sealed result.
- If the smoke test or the first run fails (loader, depth units, NaN), stop, record it here, and return the slots to r23. No retries beyond one resume.
