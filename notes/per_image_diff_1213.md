# 逐張圖比較：A vs LDResCP（OCID dev，d2，stage 1，seed 11, 22, 33）

> 投影片用法（Codex 12/13）：標明「OCID dev、固定 seed、場景 bootstrap、百分點」。CI 只反映場景抽樣，不含 seed 變異；dev 的 s11、s33 曾用來選出這個方法。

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
- 逐張清單、序列名和例圖候選只放本機：`_raw/per_image_1213/per_image_diff_1213_detail.md`、`_raw/per_image_1213/per_image_diff_1213_ranked.csv`（等於 dev 切分的一部分，不公開）
