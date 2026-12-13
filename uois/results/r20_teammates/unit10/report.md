# r20 unit 10

- status: DONE
- updated: 2026-12-13 13:39
- GPU: Tesla V100-PCIE-32GB, 32768 MiB, 535.309.01
- code commit: 056dec5ce7decfd9808d315d00f2b36c1297da8a
- return_unit10.tar: 764712960 bytes, md5 f6d56920b88851ab336f334adfbd4b90 (archive created; it is handed in through the team drive, not GitHub)

| run | iterations | last-1000-iter mean loss | first 200 steps vs reference | NaN |
|---|---|---|---|---|
| RGB_s44 | 20000 / 20000 | 4.246 | （沒有參考值，不用比） | 0 |
| DEPTH_s44 | 20000 / 20000 | 9.053 | （沒有參考值，不用比） | 0 |

Dev scores, computed on this card with the shared evaluator (checkpoint chosen on TOD-val, scored on OCID-dev 748 images):

| run | checkpoint | TOD-val OF | OF | BF | P75 | merge | missed | overseg |
|---|---|---|---|---|---|---|---|---|
| RGB_s44 | model_final | 96.41 | 80.24 | 70.34 | 68.85 | 26.93 | 1.26 | 2.83 |
| DEPTH_s44 | model_final | 95.27 | 86.03 | 80.19 | 74.52 | 23.79 | 0.25 | 1.76 |

Exploratory, dev data only (DAF_LOG.md, r20 / r21).
