#!/usr/bin/env python3
"""Generate LibreLane config using the pinned Tiny Tapeout geometry helper."""
import json,os,subprocess,sys
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parent.parent
os.chdir(ROOT);sys.path.insert(0,str(ROOT/'tt'))
from librelane_utils import librelane_user_config
p=yaml.safe_load(Path('info.yaml').read_text())['project']
x,y=map(int,p['tiles'].split('x'))
if x*y>18:raise SystemExit(f"{p['tiles']} exceeds the 18-tile ceiling")
expected='76fd03a5b3f83f2dedb358d35bf6daa1874f5e4c'
revision=subprocess.check_output(['git','-c','safe.directory='+str(ROOT/'tt'),'-C','tt','rev-parse','HEAD'],text=True).strip()
if revision!=expected:raise SystemExit(f'Expected support tools {expected}, found {revision}')
user=librelane_user_config('gf180mcuD',p['tiles'],p['top_module'],['dir::'+s for s in p['source_files']],'dir::../tt/tech/gf180mcuD')
Path('src/user_config.json').write_text(json.dumps(user,indent=2)+'\n')
config={k:v for k,v in json.loads(Path('src/config.json').read_text()).items() if not k.startswith('//')}
config.update(user)
Path('src/config_merged.json').write_text(json.dumps(config,indent=2)+'\n')
print(f"Configured {p['tiles']} ({x*y} tiles), top={p['top_module']}")
