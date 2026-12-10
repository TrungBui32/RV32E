#!/usr/bin/env python3
"""Run official prechecks and pin-level gate simulation on a completed layout."""
import argparse,json,os,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
os.chdir(ROOT)
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--run',type=Path,default=Path('runs/wokwi'))
p.add_argument('--pdk-root',type=Path,help='Override the matching PDK location when moving artifacts')
p.add_argument('--precheck-pdk-root',type=Path,help='GF checking PDK root used by the official precheck action')
a=p.parse_args();run=a.run.resolve();final=run/'final'
metrics=json.loads((final/'metrics.json').read_text())
electrical=['timing__setup_vio__count','timing__hold_vio__count',
 'design__max_slew_violation__count','design__max_cap_violation__count',
 'design__max_fanout_violation__count',
 'timing__unannotated_net_filtered__count']
corners=[f'{rc}_{pvt}' for rc in ['nom','min','max']
 for pvt in ['tt_025C_3v30','ss_125C_3v00','ff_n40C_3v60']]
required=electrical+['magic__drc_error__count','design__lvs_error__count',
 'antenna__violating__nets','route__drc_errors']
required += [f'{k}__corner:{c}' for k in electrical for c in corners]
missing=[k for k in required if k not in metrics]
bad={k:metrics[k] for k in required if k in metrics and metrics[k]!=0}
if missing or bad:raise SystemExit(f'Extracted signoff incomplete or failed: missing={missing}, violations={bad}')
expected='76fd03a5b3f83f2dedb358d35bf6daa1874f5e4c'
revision=subprocess.check_output(['git','-c','safe.directory='+str(ROOT/'tt'),'-C','tt','rev-parse','HEAD'],text=True).strip()
if revision!=expected:raise SystemExit(f'Expected support tools {expected}, found {revision}')
info=__import__('yaml').safe_load(Path('info.yaml').read_text())
top=info['project']['top_module'];out=ROOT/'runs/release';out.mkdir(parents=True,exist_ok=True)
for area,suffix,dest in [('gds','.gds','.gds'),('lef','.lef','.lef'),('pnl','.pnl.v','.v')]:
 src=final/area/(top+suffix)
 if not src.is_file():raise SystemExit(f'Completed artifact required: {src}')
 shutil.copyfile(src,out/(top+dest))
shutil.copyfile('info.yaml',out/'info.yaml')
resolved=json.loads((run/'resolved.json').read_text())
pdk=a.pdk_root or Path(resolved['PDK_ROOT'])
if not (pdk/resolved['PDK']).is_dir():
 pdk=ROOT/'.tools/pdks/ciel/gf180mcu/versions'/Path(resolved['PDK_ROOT']).name
if not (pdk/resolved['PDK']).is_dir():raise SystemExit('Matching PDK missing; mount the cache or provide --pdk-root')
pdk=pdk.resolve()
check_revision='e8daeda73ca8f5814dbc0b11d1d05802251a3750'
check_pdk=a.precheck_pdk_root
if check_pdk is None:
 candidates=[pdk.parent/check_revision,
  pdk/'ciel/gf180mcu/versions'/check_revision,
  ROOT/'.tools/pdks/ciel/gf180mcu/versions'/check_revision]
 check_pdk=next((x for x in candidates if (x/resolved['PDK']).is_dir()),None)
if check_pdk is None or not (check_pdk/resolved['PDK']).is_dir():
 raise SystemExit(f'Install official GF checking PDK {check_revision} or provide --precheck-pdk-root')
env=dict(os.environ,PDK=resolved['PDK'],PDK_ROOT=str(pdk))
check_env=dict(env,PDK_ROOT=str(check_pdk.resolve()))
# The following checks operate locally; they do not submit or upload the design.
with (out/'precheck.log').open('w') as log:
 check=subprocess.run([sys.executable,'precheck.py','--tech','gf180mcuD','--gds',str(out/(top+'.gds'))],cwd=ROOT/'tt/precheck',env=check_env,stdout=log,stderr=subprocess.STDOUT)
if Path('tt/precheck/reports').is_dir():shutil.copytree('tt/precheck/reports',out/'precheck',dirs_exist_ok=True)
shutil.copyfile(out/(top+'.v'),'test/gate_level_netlist.v')
for stale in [Path('test/results.xml'),out/'gate_level.xml']:
 stale.unlink(missing_ok=True)
with (out/'gate_level.log').open('w') as log:
 gate=subprocess.run(['make','GATES=yes'],cwd='test',env=env,stdout=log,stderr=subprocess.STDOUT)
result=subprocess.run([sys.executable,'-m','cocotb_tools.check_results','test/results.xml']) if gate.returncode==0 else gate
if Path('test/results.xml').is_file():shutil.copyfile('test/results.xml',out/'gate_level.xml')
if check.returncode or gate.returncode or result.returncode:
 raise SystemExit(f'Local validation failed; inspect {out}')
print(f'PASS official precheck and gate-level UART/SPI boot: {out}')
