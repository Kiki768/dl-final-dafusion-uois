# r20 unit 3

- status: DONE
- updated: 2026-12-14 04:17
- GPU: Tesla V100-PCIE-32GB, 32768 MiB, 535.309.01
- code commit: 056dec5ce7decfd9808d315d00f2b36c1297da8a
- return_unit3.tar: 1379655680 bytes, md5 cbc422533d38810d10545994cf0cb3e4 (archive created; it is handed in through the team drive, not GitHub)

| run | iterations | last-1000-iter mean loss | first 200 steps vs reference | NaN |
|---|---|---|---|---|
| ACP60k_s33 | 60000 / 60000 | 3.935 | LOSS_OK | 0 |
| LDRes60k_s33 | 60000 / 60000 | 3.950 | LOSS_OK | 0 |

Dev scores, computed on this card with the shared evaluator (checkpoint chosen on TOD-val, scored on OCID-dev 748 images):

| run | checkpoint | TOD-val OF | OF | BF | P75 | merge | missed | overseg |
|---|---|---|---|---|---|---|---|---|
| ACP60k_s33 | model_final | 97.54 | 81.02 | 72.49 | 70.40 | 24.93 | 2.16 | 2.74 |
| LDRes60k_s33 | model_final | 98.09 | 87.08 | 82.67 | 77.53 | 20.66 | 0.25 | 1.82 |

Exploratory, dev data only (DAF_LOG.md, r20 / r21).
