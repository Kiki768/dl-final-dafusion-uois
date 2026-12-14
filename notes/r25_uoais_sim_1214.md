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

## Amendment 1 (12/14 ~17:00, after Codex review notes/codex_r25_review_1214.md; still before any r25 run or smoke result)
- Depth units measured on the card: UOAIS-Sim raw depth p50 ~4,300-8,800 (bin scenes) = 0.1 mm units; TOD is mm. Copy-paste's fixed 50 mm front offset and the
  mm-calibrated depth noise would be 10x off. New switch INPUT.TRAIN_DEPTH_SCALE (default 1.0 = old behaviour, train-only, mapper `_read_raw`, donors included);
  all r25 runs use 0.1. Evaluation never scales. This departs from the upstream UOAIS recipe (which reads 0.1 mm as mm); stated with every r25 number.
- Q1 fixed to the paired baseline: A mean over s11 / s22 = 81.685 (82.157, 81.213), gap to 92.1 = 10.415, half = +5.2075 pp.
  Claim only "UA closes at least half of the nominal gap" if mean(UA - A) OF >= +5.2075 and UA - A OF > 0 on both seeds. Never "the gap is mainly the data":
  the protocols differ (backbone, samples, split, evaluator, post-processing).
- Sensitivity check, fixed now: every Q1 / Q2 difference is also reported with model_final for all runs (no TOD-val choice); the TOD-val-selected number stays primary.
  No choosing between the two after seeing them.
- Failure rules: a missing pair -> no success claim for that question. NaN or a loader / unit error -> stop that run, no resume; only an infrastructure interruption may resume once.
- r25 is an owner-approved exception to "train on TOD train only" (AGENTS.md rule 3): UOAIS-Sim is synthetic, shares no images with OCID / OSD / TOD-test, and no r25 result is used for any choice.
- Smoke test runs both loader paths: UA (RLE annotations, no copy-paste) and ULDResCP (bitmask path with copy-paste).

## Smoke + queue (12/14 ~17:20)
- smoke_r25 PASSED: DEPTHCHECK n_train=45000, train p50 703.0 vs eval p50 7030.0 (ratio 0.100); UA and ULDResCP 40 it rc=0, 3 checkpoints, no NaN
  (the one "nan" grep hit is the RETINANET config key, present in every run's log), reload + inference on 3 OCID-dev images rc=0.
- Queued: w1 UA_s11, ULDResCP_s11 after ValidGate_s33; w2 UA_s22, ULDResCP_s22 after ValidGate_s44 (backups runs_*.before_r25.txt on the card).
- To do when results arrive: OCID-dev with model_final for UA / ULDResCP / A / LDResCP at s11, s22 (sensitivity check, amendment 1).
