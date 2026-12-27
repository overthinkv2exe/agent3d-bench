"""Re-run the published GLB validator, without Claude or engine calls."""
from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'harness'))
from validate import run
for p in sorted((root/'runs').glob('*/result.json')):
    j=json.loads(p.read_text(encoding='utf-8')); actual=run(j['task'],p.parent/'out.glb'); tolerant=run(j['task'],p.parent/'out.glb',True)
    old=j['validation']
    assert actual['pass']==old['pass'] and actual['score']==old['score'] and tolerant['pass']==old['pass_tolerant'] and tolerant['score']==old['score_tolerant'], (j['run_id'],actual,old)
    print(j['run_id'], 'matched',actual['pass'],tolerant['pass'],flush=True)
print('21/21 locked and tolerant geometry validations match.')