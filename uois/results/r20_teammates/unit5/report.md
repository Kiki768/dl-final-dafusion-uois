# r20 unit 5

- status: DONE
- updated: 2026-12-13 13:39
- GPU: Tesla V100-PCIE-32GB, 32768 MiB, 535.309.01
- code commit: 056dec5ce7decfd9808d315d00f2b36c1297da8a
- return_unit5.tar: 1379665920 bytes, md5 2df06f8d8bef2602e65a44e3167121ec (archive created; it is handed in through the team drive, not GitHub)

| run | iterations | last-1000-iter mean loss | first 200 steps vs reference | NaN |
|---|---|---|---|---|
| ACP60k_s22 | 60000 / 60000 | 3.848 | LOSS_OK | 0 |
| LDRes60k_s22 | 60000 / 60000 | 3.658 | LOSS_OK | 0 |

Dev scores, computed on this card with the shared evaluator (checkpoint chosen on TOD-val, scored on OCID-dev 748 images):

| run | checkpoint | TOD-val OF | OF | BF | P75 | merge | missed | overseg |
|---|---|---|---|---|---|---|---|---|
| ACP60k_s22 | model_final | 97.62 | 81.92 | 72.62 | 72.39 | 23.86 | 1.21 | 2.97 |
| LDRes60k_s22 | model_final | 98.11 | 86.52 | 81.59 | 76.56 | 21.31 | 0.32 | 2.30 |

Exploratory, dev data only (DAF_LOG.md, r20 / r21).
