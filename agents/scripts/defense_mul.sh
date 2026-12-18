#!/usr/bin/env bash
# Execute on cmp00 with bash. Both flows write only into a new private run directory.
set -eu
base="$HOME/isca26hw/micro26rcf/playground/pe_sweep_v2"
run=$(mktemp -d "$HOME/isca26hw/micro26rcf/playground/defense_mul_XXXXXXXX")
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
s=p.read_text().replace("designs.append(reg_design(24))", """FMT['bf16']=('fp',16,8,7)
# E2M1 sign-magnitude product. Low eight bits represent 4 * |a*b|.
body='''
    wire [1:0] ea=a[2:1], eb=b[2:1];
    wire [1:0] ma={|ea,a[0]}, mb={|eb,b[0]};
    wire [1:0] sa=(ea==0)?0:ea-1'b1, sb=(eb==0)?0:eb-1'b1;
    wire [2:0] sh={1'b0,sa}+{1'b0,sb};
    wire [3:0] prod=ma*mb;
    wire [7:0] mag={4'b0,prod} << sh;
    assign z={a[3]^b[3],mag};
'''
designs=[binop_design('mul','bf16'),unit_design('mul_fp4xfp4_exact',[['a',4],['b',4]],9,body,dict(t='fp4',legacy_name='mul_fp4',**{'class':'mul'}))]
""")
assert "mul_fp4xfp4_exact" in s
p.write_text(s)
p=Path('golden/gen_golden.py')
s=p.read_text().replace("N_RANDOM = 5000","from fpmodel import Fmt\nFP['bf16']=Fmt(8,7)\nN_RANDOM = 5000")
s=s.replace('    if not is_fp(t):\n        w = INT_W[t]',"""    if t == 'fp4':
        twice=[0,1,2,3,4,6,8,12]
        return Cand({(((a^b)>>3)<<8) | (twice[a&7]*twice[b&7])})
    if not is_fp(t):
        w = INT_W[t]""")
s=s.replace("        if w <= 8:","        if t=='fp4':\n            rows=[(0,0,0)]+[(1,a,b) for a in range(16) for b in range(16)]+[(1,0,0)]\n        elif w <= 8:")
p.write_text(s)
PY
python scripts/gen_rtl.py
bash scripts/run_test.sh > logs/test.log 2>&1 || { cat logs/test.log; exit 1; }
cat logs/test.log
grep -q 'passed 2; failed: none' logs/test.log
for d in mul_bf16xbf16_bf16 mul_fp4xfp4_exact; do
 bash scripts/run_syn.sh "$d" > "logs/$d.log" 2>&1
 grep ' u_core ' work/synth/"$d"/*/rpt/area/*.area_depth2.rpt
done
python scripts/collect.py >logs/collect.log 2>&1
cat pe_summary_v2.csv
