#!/usr/bin/env bash
# Execute on cmp00 with bash. Both flows write only into a new private run directory.
set -eu
base="$HOME/isca26hw/micro26rcf/playground/pe_sweep_v2"
run=$(mktemp -d "$HOME/isca26hw/micro26rcf/playground/defense_mac_XXXXXXXX")
echo "$run"
cd "$base"
mkdir -p "$run"/{src/pe,syn/synth,golden,logs}
cp -r scripts "$run"/
cp src/file_list.f "$run/src/"
cp src/pe/pe_lib.v "$run/src/pe/"
cp golden/*.py "$run/golden/"
cp -r syn/synth/{run_pe.csh,script} "$run/syn/synth/"
cd "$run"
python - <<'PY'
from pathlib import Path
p=Path('scripts/gen_rtl.py')
s=p.read_text().replace("designs.append(reg_design(24))","""designs.append(reg_design(24))
FMT['int18'] = ('int', 18, None, None)
designs = [mac_design('fp16', 'fp16'), mac_design('int8', 'int18')]""")
assert 'mac_design(\'int8\', \'int18\')' in s
p.write_text(s)
p=Path('golden/gen_golden.py')
p.write_text(p.read_text().replace('0xffff','((1 << INT_W[y]) - 1)').replace('keep low 16 bits','keep accumulator width').replace('N_MAC = 4000',"INT_W['int18'] = 18\nN_MAC = 4000"))
PY
python scripts/gen_rtl.py
cat designs.txt
bash scripts/run_test.sh >logs/test.log 2>&1
cat logs/test.log
grep -q 'passed 2; failed: none' logs/test.log
for d in mac_fp16xfp16_fp16 mac_int8xint8_int18; do
  bash scripts/run_syn.sh "$d" >"logs/$d.log" 2>&1
  grep ' u_core ' work/synth/"$d"/*/rpt/area/*.area_depth2.rpt
done
python scripts/collect.py >logs/collect.log 2>&1
cat pe_summary_v2.csv
