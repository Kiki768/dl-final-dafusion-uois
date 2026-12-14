# r20 unit 12

- status: DONE
- updated: 2026-12-13 13:39
- GPU: Tesla V100-PCIE-32GB, 32768 MiB, 535.309.01
- code commit: 056dec5ce7decfd9808d315d00f2b36c1297da8a
- return_unit12.tar: 1370931200 bytes, md5 01090d1616d5d5b4ec9d96ba39e7d677 (archive created; it is handed in through the team drive, not GitHub)

| run | iterations | last-1000-iter mean loss | first 200 steps vs reference | NaN |
|---|---|---|---|---|
| A_s66 | 20000 / 20000 | 4.032 | （沒有參考值，不用比） | 0 |
| LDResCP_s66 | 20000 / 20000 | 5.271 | （沒有參考值，不用比） | 0 |

Dev scores, computed on this card with the shared evaluator (checkpoint chosen on TOD-val, scored on OCID-dev 748 images):

| run | checkpoint | TOD-val OF | OF | BF | P75 | merge | missed | overseg |
|---|---|---|---|---|---|---|---|---|
| A_s66 | model_final | 96.46 | 79.73 | 70.30 | 67.68 | 28.38 | 2.20 | 2.92 |
| LDResCP_s66 | model_final | 97.14 | 88.58 | 84.00 | 82.16 | 16.00 | 0.18 | 1.22 |

Exploratory, dev data only (DAF_LOG.md, r20 / r21).
