#!/bin/bash
# r25 smoke: UOAIS-Sim training through the TOD pipeline. 40 iters + ckpt save + reload/infer on 3 OCID-dev imgs.
# Checks: the train set is uoais_sim_train (record count logged), no NaN, copy-paste active on the COCO/RLE path.
source /root/uois/venv/bin/activate
export DAFUSION_DATASETS=/opt/uoisl/tod_train_v1 DAFUSION_CHECKPOINTS=/root/uois/ckpt/daf WANDB_MODE=disabled PYTHONUNBUFFERED=1 TMPDIR=/root/uois/tmp
cd /root/uois/repos/DA-Fusion/dafusion
O=/root/uois/results/smoke_r25.txt; : > $O
[ -e $DAFUSION_DATASETS/UOAIS-Sim ] || ln -s /opt/uoisl/uoais_sim/UOAIS-Sim $DAFUSION_DATASETS/UOAIS-Sim
X="MODEL.DAFUSION.DC_MODE local_depth"; H="MODEL.DAFUSION.BOUNDARY_SOURCE depth_res2"; P="INPUT.COPY_PASTE True INPUT.COPY_PASTE_PROB 0.5 INPUT.COPY_PASTE_N 3"
run() { n=$1; g=$2; shift 2; out=/root/uois/runs/daf/smoke_r25_$n
  rm -rf $out
  python /root/uois/heads/w2_train.py --num-gpus 1 --config-file /root/uois/daf_cfg/tod_swinT_$g.yaml SEED 11 SOLVER.IMS_PER_BATCH 2 \
    SOLVER.MAX_ITER 40 SOLVER.WARMUP_ITERS 5 SOLVER.CHECKPOINT_PERIOD 20 OUTPUT_DIR $out DATASETS.TRAIN '("uoais_sim_train",)' INPUT.TRAIN_DEPTH_SCALE 0.1 "$@" > /root/uois/logs/smoke_r25_$n.log 2>&1
  rc=$?
  cfg=$(grep -A1 -E "^  TRAIN:" $out/config.yaml 2>/dev/null | tr -s " " | tr "\n" " "; grep -E "DC_MODE|BOUNDARY_SOURCE|COPY_PASTE:|TRAIN_DEPTH_SCALE" $out/config.yaml 2>/dev/null | tr -s " " | tr "\n" " ")
  nrec=$(grep -o -E "Loaded [0-9]+ images.*|[0-9]+ (records|images) (in|from) [^ ]*uoais[^ ]*" /root/uois/logs/smoke_r25_$n.log | head -2 | tr "\n" " ")
  last=$(grep -o "iter: 39 .*" $out/log.txt 2>/dev/null | grep -o "total_loss: [0-9.a-z]*\|max_mem: [0-9]*M" | tr "\n" " ")
  nan=$(grep -c -i "nan" $out/log.txt 2>/dev/null)
  echo "$n train rc=$rc ckpts=[$(ls $out | grep -c '^model_')] cfg=[$cfg] data=[$nrec] it39=[$last] nan_lines=$nan" >> $O
  python /root/uois/heads/eval_daf.py --run $out --ckpt model_final.pth --data ocid_dev --limit 3 --tag TESTSMOKE_r25_$n > /root/uois/logs/testsmoke_r25_$n.log 2>&1
  echo "$n infer rc=$? $(grep RESULT /root/uois/logs/testsmoke_r25_$n.log | cut -c1-200)" >> $O
}
# depth-unit check: train mapper with TRAIN_DEPTH_SCALE 0.1 vs eval mapper, same UOAIS record (expect ratio 0.1 / 1.0)
python - >> $O 2>&1 <<'PY'
import numpy as np
from detectron2.config import get_cfg
from dafusion.config import add_dafusion_config
from dafusion.data.datasets import register_uois  # noqa
from detectron2.data import DatasetCatalog
from dafusion.data.dataset_mappers.dafusion_mapper import DAFusionDatasetMapper
cfg = get_cfg(); add_dafusion_config(cfg)
cfg.merge_from_file("/root/uois/daf_cfg/tod_swinT_B.yaml")
cfg.merge_from_list(["DATASETS.TRAIN", '("uoais_sim_train",)', "INPUT.TRAIN_DEPTH_SCALE", "0.1"])
rec = DatasetCatalog.get("uoais_sim_train")[0]
tr, ev = DAFusionDatasetMapper(cfg, True), DAFusionDatasetMapper(cfg, False)
a, b = tr._read_raw(rec["depth_file_name"]), ev._read_raw(rec["depth_file_name"])
print("DEPTHCHECK n_train=%d train_p50=%.1f eval_p50=%.1f ratio=%.3f" % (len(DatasetCatalog.get("uoais_sim_train")), np.median(a[a>0]), np.median(b[b>0]), np.median(a[a>0])/np.median(b[b>0])))
PY
run UA A
run ULDResCP B $X $H $P
rm -f /root/uois/results/daf_eval/TESTSMOKE_r25_*; rm -rf /root/uois/preds/daf/TESTSMOKE_r25_*
echo "SMOKE_R25_DONE $(date +%m/%d_%H:%M)" >> $O
