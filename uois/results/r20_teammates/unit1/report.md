# r20 unit 1

- status: DONE
- updated: 2026-12-13 12:09
- GPU: Tesla V100-PCIE-32GB, 32768 MiB, 535.309.01
- code commit: 056dec5ce7decfd9808d315d00f2b36c1297da8a
- return_unit1.tar: 1379665920 bytes, md5 a9fc434d20b14eeb8b9b00aa6d51fc04 (archive created; it is handed in through the team drive, not GitHub)

| run | iterations | last-1000-iter mean loss | first 200 steps vs reference | NaN |
|---|---|---|---|---|
| A60k_s33 | 60000 / 60000 | 3.453 | LOSS_OK | 0 |
| LDResCP60k_s33 | 60000 / 60000 | 4.289 | LOSS_OK | 0 |

Dev scores, computed on this card with the shared evaluator (checkpoint chosen on TOD-val, scored on OCID-dev 748 images):

| run | checkpoint | TOD-val OF | OF | BF | P75 | merge | missed | overseg |
|---|---|---|---|---|---|---|---|---|
| A60k_s33 | model_final | 97.98 | 77.28 | 68.14 | 60.74 | 34.85 | 2.79 | 2.38 |
| LDResCP60k_s33 | model_final | 97.98 | 86.78 | 82.50 | 77.45 | 20.95 | 0.25 | 1.85 |

Exploratory, dev data only (DAF_LOG.md, r20 / r21).
