# 逐張圖比較：A vs LDResCP（OCID dev，d2，stage 1，seed 11, 22, 33）

> 投影片用法（Codex 12/13）：標明「OCID dev、固定 seed、場景 bootstrap、百分點」。CI 只反映場景抽樣，不含 seed 變異；dev 的 s11、s33 曾用來選出這個方法。
>
> 完整的 597 張逐圖表（`per_image_diff_1213_ranked.csv`）等於 OCID dev 的切分清單，依 AGENTS.md 不放公開 repo，只留在 owner 本機（`_raw/per_image_1213/`）。

- 檢查：A_s11 由 pairs 聚合的每張圖數字和 images.csv 不同的張數 = 0
- 所有 run 的 GT pair 完全一樣（5251 對，沒有重複）
- 597 張圖；各 run 的相鄰對數不一致的圖：0（應為 0，GT 一樣）
- 28 個 scene_group（bootstrap 以它為單位重抽；scene_group 把同一場景的上下兩個視角算成一個）

| seed | A 合併率 | LDResCP 合併率 | 差（A − B） |
|---|---|---|---|
| s11 | 21.61% | 15.43% | +6.19% |
| s22 | 24.97% | 16.61% | +8.36% |
| s33 | 29.54% | 13.16% | +16.38% |
| 合併 | 25.37% | 15.06% | +10.31% |

**合併率差（A − LDResCP）= +10.31%，95% CI [+6.67%, +14.16%]**（scene_group bootstrap 5000 次；100.0% 的重抽差 > 0）。各 seed 的差：+6.19%, +8.36%, +16.38%。

- 有相鄰物體的圖 597 張（另有 151 張沒有相鄰對，不影響合併率）。平均合併數有變：418 張；至少一個 seed 有變：431 張
- 3 個 seed 都是 LDResCP 比較少合併：149 張；3 個 seed 都是 LDResCP 比較多：11 張
- 「3 個 seed 都更糟」的 11 張分布在：ARID10/floor/bottom/mixed/seq01（4 張）；ARID10/table/bottom/fruits/seq20（2 張）；ARID10/table/top/fruits/seq20（2 張）；ARID10/floor/bottom/non-fruits/seq40（1 張）；ARID10/table/bottom/non-fruits/seq11（1 張）；YCB10/table/bottom/curved/seq36（1 張）
- 修好最多合併的序列：YCB10/table/top/mixed/seq21（+42.3）；ARID20/table/top/seq07（+38.0）；ARID10/table/top/curved/seq07（+33.7）；ARID10/table/bottom/mixed/seq04（+32.3）；ARID20/table/bottom/seq01（+28.0）
- 淨增加合併最多的序列（不代表失敗集中在這類物品）：ARID10/table/top/fruits/seq20（-18.7）；ARID10/table/bottom/fruits/seq20（-13.0）；ARID10/floor/bottom/mixed/seq01（-5.0）

## LDResCP 修好最多的 15 張（投影片例圖候選：每個 seed 都比較好的優先）

| 序列 | 影格 | 相鄰對 | A 合併（各 seed） | B 合併（各 seed） |
|---|---|---|---|---|
| YCB10/table/top/mixed/seq21 | result_2018-08-24-13-18-17.png | 14 | 13 13 13 | 1 1 0 |
| YCB10/table/top/mixed/seq21 | result_2018-08-24-13-17-53.png | 12 | 11 7 12 | 0 1 0 |
| YCB10/table/top/mixed/seq21 | result_2018-08-24-13-16-51.png | 10 | 10 9 10 | 4 1 0 |
| ARID10/table/bottom/mixed/seq04 | result_2018-08-23-10-30-25.png | 9 | 9 9 9 | 1 2 2 |
| ARID10/table/top/curved/seq07 | result_2018-08-23-10-59-20.png | 12 | 7 8 8 | 1 0 1 |
| YCB10/table/top/mixed/seq21 | result_2018-08-24-13-16-33.png | 8 | 8 7 8 | 2 0 0 |
| ARID10/table/bottom/curved/seq07 | result_2018-08-23-10-59-49.png | 16 | 8 5 8 | 0 1 0 |
| ARID10/table/top/curved/seq07 | result_2018-08-23-10-58-53.png | 11 | 7 8 10 | 0 4 1 |
| ARID10/table/top/curved/seq07 | result_2018-08-23-10-59-41.png | 14 | 7 7 7 | 1 0 0 |
| ARID20/table/bottom/seq01 | result_2018-08-21-11-23-03.png | 26 | 6 8 8 | 1 0 2 |
| ARID10/table/bottom/mixed/seq04 | result_2018-08-23-10-29-56.png | 7 | 7 7 7 | 1 1 1 |
| ARID20/table/bottom/seq01 | result_2018-08-21-11-23-45.png | 27 | 6 6 9 | 2 1 2 |
| ARID20/floor/top/seq10 | result_2018-08-20-14-36-02.png | 25 | 7 5 9 | 2 2 2 |
| ARID20/table/bottom/seq01 | result_2018-08-21-11-22-40.png | 23 | 5 6 7 | 1 0 2 |
| ARID20/table/top/seq07 | result_2018-08-21-14-20-11.png | 16 | 2 7 7 | 0 1 0 |

## LDResCP 變更糟最多的 15 張（失敗例候選）

| 序列 | 影格 | 相鄰對 | A 合併（各 seed） | B 合併（各 seed） |
|---|---|---|---|---|
| ARID10/table/top/fruits/seq20 | result_2018-08-23-13-53-58.png | 11 | 11 3 1 | 11 11 11 |
| ARID10/table/top/fruits/seq20 | result_2018-08-23-13-53-37.png | 10 | 6 2 5 | 8 10 10 |
| ARID10/table/top/fruits/seq20 | result_2018-08-23-13-53-11.png | 8 | 6 3 4 | 8 7 8 |
| ARID10/table/bottom/fruits/seq20 | result_2018-08-23-13-53-46.png | 9 | 5 4 8 | 8 9 9 |
| ARID10/table/bottom/fruits/seq20 | result_2018-08-23-13-53-18.png | 7 | 4 3 4 | 7 5 7 |
| ARID10/table/bottom/fruits/seq20 | result_2018-08-23-13-50-54.png | 4 | 1 1 4 | 4 4 4 |
| ARID10/floor/top/fruits/seq37 | result_2018-08-23-17-35-41.png | 9 | 0 0 1 | 3 3 0 |
| ARID10/table/bottom/fruits/seq20 | result_2018-08-23-13-50-13.png | 4 | 2 1 4 | 4 4 4 |
| ARID10/table/bottom/fruits/seq20 | result_2018-08-23-13-52-08.png | 5 | 2 3 5 | 5 5 5 |
| ARID10/table/bottom/fruits/seq20 | result_2018-08-23-13-52-47.png | 5 | 3 5 2 | 5 5 5 |
| ARID10/table/top/fruits/seq20 | result_2018-08-23-13-52-39.png | 7 | 7 5 2 | 7 5 7 |
| ARID10/table/top/fruits/seq20 | result_2018-08-23-13-50-46.png | 6 | 6 4 4 | 6 6 6 |
| ARID10/table/top/fruits/seq20 | result_2018-08-23-13-52-01.png | 7 | 7 5 5 | 7 7 7 |
| ARID20/floor/bottom/seq11 | result_2018-08-20-14-52-52.png | 26 | 1 4 3 | 4 4 4 |
| ARID10/floor/bottom/mixed/seq01 | result_2018-08-24-16-55-09.png | 1 | 0 0 0 | 1 1 1 |
