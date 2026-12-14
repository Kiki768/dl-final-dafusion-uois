# r20 unit 11

- status: DONE
- updated: 2026-12-13 13:39
- GPU: Tesla V100-PCIE-32GB, 32768 MiB, 535.309.01
- code commit: 056dec5ce7decfd9808d315d00f2b36c1297da8a
- return_unit11.tar: 1307269120 bytes, md5 85ab480b6dd79478955f1935a8fdba70 (archive created; it is handed in through the team drive, not GitHub)

| run | iterations | last-1000-iter mean loss | first 200 steps vs reference | NaN |
|---|---|---|---|---|
| NODS_s33 | 20000 / 20000 | 4.174 | （沒有參考值，不用比） | 0 |
| NODS_s44 | 20000 / 20000 | 4.172 | （沒有參考值，不用比） | 0 |

Dev scores, computed on this card with the shared evaluator (checkpoint chosen on TOD-val, scored on OCID-dev 748 images):

| run | checkpoint | TOD-val OF | OF | BF | P75 | merge | missed | overseg |
|---|---|---|---|---|---|---|---|---|
| NODS_s33 | model_final | 96.71 | 79.96 | 70.30 | 67.95 | 28.03 | 1.48 | 2.95 |
| NODS_s44 | model_final | 96.72 | 80.88 | 70.94 | 70.12 | 26.70 | 1.64 | 3.56 |

Exploratory, dev data only (DAF_LOG.md, r20 / r21).
