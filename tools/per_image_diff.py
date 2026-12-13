"""逐張圖比較兩個方法的「誤合併」：哪些圖 B 修好了 A 的合併、哪些圖 B 反而更糟，
再用「以場景序列為單位」的 bootstrap 算合併率差的 95% 信賴區間（同一序列的影格高度相關，不能當獨立樣本）。

輸入：eval_worker 的 ocid_dev_d2_pairs.csv（每一列 = 一對相鄰的 GT 物體，merged = 1 表示被預測成同一個）。
只用 stage 1（跟 RESULTS.md 的 merge 欄同一個數字）。

用法：
  python tools/per_image_diff.py --dir _raw/per_image_1213 --a A --b LDResCP --seeds 11,22,33 \
      --out notes/per_image_diff_1213
輸出：<out>.md（公開摘要：只有彙總數字，不列序列與影格）；
      <private>/<name>_ranked.csv 和 <private>/<name>_detail.md（逐張清單、序列名、例圖候選，等於 dev 切分的一部分，
      只放本機；--private 預設 _raw/per_image_1213，在 .gitignore 裡）
"""
from __future__ import annotations

import argparse
import csv
import random
from collections import defaultdict
from pathlib import Path


PAIR_KEYS: dict[str, set] = {}


def load_pairs(path: Path) -> dict:
    """→ {(scene_group, seq, frame): [adj, merged]}，只算 stage 1。
    同時記下每一對 GT 的 key；重複的 key 直接中止（Codex 12/13：缺一對又多一對時，數量檢查抓不到）。"""
    per = defaultdict(lambda: [0, 0])
    keys = set()
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["stage"] != "1":
                continue
            pk = (r["scene_group"], r["seq"], r["frame"], r["gt_a"], r["gt_b"])
            if pk in keys:
                raise SystemExit(f"{path.name}：GT pair 重複 {pk}")
            keys.add(pk)
            k = (r["scene_group"], r["seq"], r["frame"])
            per[k][0] += 1
            per[k][1] += int(r["merged"])
    PAIR_KEYS[path.name] = keys
    return dict(per)


def check_against_images_csv(per: dict, images_csv: Path) -> int:
    """pairs 聚合出來的每張圖數字要跟 images.csv 一樣；回傳不一樣的張數。"""
    bad = 0
    with open(images_csv, newline="") as f:
        for r in csv.DictReader(f):
            if r["stage"] != "1":
                continue
            k = (r["scene_group"], r["seq"], r["frame"])
            want = (int(r["n_adj_pairs"]), int(r["n_merged_pairs"]))
            got = tuple(per.get(k, [0, 0]))
            bad += int(want != got)
    return bad


def rate(per_list: list[dict], keys) -> float:
    adj = sum(p[k][0] for p in per_list for k in keys if k in p)
    mer = sum(p[k][1] for p in per_list for k in keys if k in p)
    return mer / adj if adj else 0.0


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--a", default="A")
    ap.add_argument("--b", default="LDResCP")
    ap.add_argument("--seeds", default="11,22,33")
    ap.add_argument("--boot", type=int, default=5000)
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--cluster", choices=["scene_group", "seq"], default="scene_group",
                    help="bootstrap 重抽的單位。scene_group = 同一個實體場景（上下兩個視角算一個），比較保守")
    ap.add_argument("--out", required=True)
    ap.add_argument("--private", default="_raw/per_image_1213",
                    help="逐張清單與序列名的輸出資料夾（不可放進公開 repo）")
    a = ap.parse_args()
    d = Path(a.dir)
    seeds = a.seeds.split(",")
    A = {s: load_pairs(d / f"{a.a}_s{s}_d2_pairs.csv") for s in seeds}
    B = {s: load_pairs(d / f"{a.b}_s{s}_d2_pairs.csv") for s in seeds}
    lines = [f"# 逐張圖比較：{a.a} vs {a.b}（OCID dev，d2，stage 1，seed {', '.join(seeds)}）", "",
             "> 投影片用法（Codex 12/13）：標明「OCID dev、固定 seed、場景 bootstrap、百分點」。CI 只反映場景抽樣，"
             "不含 seed 變異；dev 的 s11、s33 曾用來選出這個方法。", ""]

    # ---- 檢查 ----
    chk = d / f"{a.a}_s{seeds[0]}_d2_images.csv"
    if chk.exists():
        bad = check_against_images_csv(A[seeds[0]], chk)
        lines.append(f"- 檢查：{a.a}_s{seeds[0]} 由 pairs 聚合的每張圖數字和 images.csv 不同的張數 = {bad}")
    ref = next(iter(PAIR_KEYS.values()))
    for name, ks in PAIR_KEYS.items():
        if ks != ref:                              # 某個 run 少了或多了 GT pair → 會製造假改善，直接中止
            raise SystemExit(f"{name} 的 GT pair 跟其他 run 不一樣：少 {len(ref - ks)}、多 {len(ks - ref)}")
    lines.append(f"- 所有 run 的 GT pair 完全一樣（{len(ref)} 對，沒有重複）")
    keys = sorted(set().union(*[set(p) for p in list(A.values()) + list(B.values())]))
    adj_mismatch = sum(1 for k in keys if len({p.get(k, [0, 0])[0] for p in list(A.values()) + list(B.values())}) > 1)
    lines.append(f"- {len(keys)} 張圖；各 run 的相鄰對數不一致的圖：{adj_mismatch}（應為 0，GT 一樣）")
    ci = 0 if a.cluster == "scene_group" else 1
    seqs = sorted({k[ci] for k in keys})
    lines.append(f"- {len(seqs)} 個 {a.cluster}（bootstrap 以它為單位重抽；scene_group 把同一場景的上下兩個視角算成一個）")
    lines.append("")

    # ---- 每個 seed 的合併率 ----
    lines += ["| seed | " + a.a + " 合併率 | " + a.b + " 合併率 | 差（A − B） |", "|---|---|---|---|"]
    diffs = []
    for s in seeds:
        ra, rb = rate([A[s]], keys), rate([B[s]], keys)
        diffs.append(ra - rb)
        lines.append(f"| s{s} | {ra:.2%} | {rb:.2%} | {ra - rb:+.2%} |")
    ra, rb = rate(list(A.values()), keys), rate(list(B.values()), keys)
    lines.append(f"| 合併 | {ra:.2%} | {rb:.2%} | {ra - rb:+.2%} |")
    lines.append("")

    # ---- 以序列為單位的 bootstrap（每個 seed 都用同一組重抽的序列，保持成對） ----
    by_seq = defaultdict(list)
    for k in keys:
        by_seq[k[ci]].append(k)
    rng = random.Random(0)
    boots = []
    for _ in range(a.boot):
        pick = [k for sq in (rng.choice(seqs) for _ in seqs) for k in by_seq[sq]]
        boots.append(rate(list(A.values()), pick) - rate(list(B.values()), pick))
    boots.sort()
    lo, hi = boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]
    frac_pos = sum(x > 0 for x in boots) / len(boots)
    lines.append(f"**合併率差（{a.a} − {a.b}）= {ra - rb:+.2%}，95% CI [{lo:+.2%}, {hi:+.2%}]**"
                 f"（{a.cluster} bootstrap {a.boot} 次；{frac_pos:.1%} 的重抽差 > 0）。"
                 f"各 seed 的差：{', '.join(f'{x:+.2%}' for x in diffs)}。")
    lines.append("")

    # ---- 每張圖排序 ----
    rows = []
    for k in keys:
        ma = [A[s].get(k, [0, 0])[1] for s in seeds]
        mb = [B[s].get(k, [0, 0])[1] for s in seeds]
        adj = A[seeds[0]].get(k, [0, 0])[0]
        better = sum(x > y for x, y in zip(ma, mb))
        worse = sum(x < y for x, y in zip(ma, mb))
        rows.append(dict(scene_group=k[0], seq=k[1], frame=k[2], adj_pairs=adj,
                         merged_A_mean=round(sum(ma) / len(ma), 3), merged_B_mean=round(sum(mb) / len(mb), 3),
                         diff=round((sum(ma) - sum(mb)) / len(seeds), 3), seeds_B_better=better, seeds_B_worse=worse,
                         merged_A=" ".join(map(str, ma)), merged_B=" ".join(map(str, mb))))
    rows.sort(key=lambda r: (-r["diff"], -r["seeds_B_better"]))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    priv = Path(a.private) / out.name
    priv.parent.mkdir(parents=True, exist_ok=True)
    with open(f"{priv}_ranked.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    n = len(seeds)
    all_better = sum(r["seeds_B_better"] == n for r in rows)
    all_worse = sum(r["seeds_B_worse"] == n for r in rows)
    changed = sum(r["diff"] != 0 for r in rows)
    any_changed = sum(r["merged_A"] != r["merged_B"] for r in rows)
    lines.append(f"- 有相鄰物體的圖 {len(rows)} 張（另有 {748 - len(rows) if len(rows) <= 748 else 0} 張沒有相鄰對，不影響合併率）。"
                 f"平均合併數有變：{changed} 張；至少一個 seed 有變：{any_changed} 張")
    lines.append(f"- {n} 個 seed 都是 {a.b} 比較少合併：{all_better} 張；{n} 個 seed 都是 {a.b} 比較多：{all_worse} 張")
    lines.append(f"- 逐張清單、序列名和例圖候選只放本機：`{priv.as_posix()}_detail.md`、`{priv.as_posix()}_ranked.csv`（等於 dev 切分的一部分，不公開）")
    detail = list(lines[:1]) + [""]
    worse_seqs = defaultdict(int)
    for r in rows:
        if r["seeds_B_worse"] == n:
            worse_seqs[r["seq"]] += 1
    detail.append(f"- 「{n} 個 seed 都更糟」的 {all_worse} 張分布在：" +
                 "；".join(f"{s}（{c} 張）" for s, c in sorted(worse_seqs.items(), key=lambda x: -x[1])))
    # 哪些序列貢獻最多
    seq_gain = defaultdict(float)
    for r in rows:
        seq_gain[r["seq"]] += r["diff"]
    top_seq = sorted(seq_gain.items(), key=lambda x: -x[1])[:5]
    bot_seq = sorted(seq_gain.items(), key=lambda x: x[1])[:3]
    detail.append("- 修好最多合併的序列：" + "；".join(f"{s}（{g:+.1f}）" for s, g in top_seq))
    detail.append("- 淨增加合併最多的序列（不代表失敗集中在這類物品）：" + "；".join(f"{s}（{g:+.1f}）" for s, g in bot_seq))
    detail += ["", f"## {a.b} 修好最多的 {a.top} 張（投影片例圖候選：每個 seed 都比較好的優先）", "",
              "| 序列 | 影格 | 相鄰對 | A 合併（各 seed） | B 合併（各 seed） |", "|---|---|---|---|---|"]
    for r in rows[:a.top]:
        detail.append(f"| {r['seq']} | {r['frame']} | {r['adj_pairs']} | {r['merged_A']} | {r['merged_B']} |")
    detail += ["", f"## {a.b} 變更糟最多的 {a.top} 張（失敗例候選）", "",
              "| 序列 | 影格 | 相鄰對 | A 合併（各 seed） | B 合併（各 seed） |", "|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (r["diff"], -r["seeds_B_worse"]))[:a.top]:
        detail.append(f"| {r['seq']} | {r['frame']} | {r['adj_pairs']} | {r['merged_A']} | {r['merged_B']} |")
    Path(f"{out}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    Path(f"{priv}_detail.md").write_text("\n".join(detail) + "\n", encoding="utf-8")
    print("\n".join(lines[:22]))
    print(f"\n→ {out}.md（公開）；{priv}_detail.md、{priv}_ranked.csv（本機）")


if __name__ == "__main__":
    main()
