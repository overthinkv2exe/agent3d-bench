"""Offline release/metric integrity audit; standard library only."""
from pathlib import Path
import csv, hashlib, json
root=Path(__file__).resolve().parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=root/'SHA256SUMS'
verified=0
for line in manifest.read_text(encoding='utf-8-sig').splitlines():
    expected,name=line.split('  ',1); p=root/name
    assert p.is_file() and sha(p)==expected,name
    verified+=1
rows=list(csv.DictReader((root/'results/metrics.csv').open(encoding='utf-8')))
assert len(rows)==len({(r['task'],r['engine']) for r in rows})==21
totals={}
for r in rows:
    run=root/'runs'/f"{r['task']}__{r['engine']}"
    j=json.loads((run/'result.json').read_text(encoding='utf-8'))
    assert int(r['output_tokens'])==j['tokens']['output']==j['crosscheck']['modelUsage_output']
    assert (r['pass']=='True')==j['validation']['pass']
    assert (r['pass_tolerant_posthoc']=='True')==j['validation']['pass_tolerant']
    assert sha(run/'prompt.md')==j['prompt_sha256']
    assert (run/'out.glb').is_file()
    totals[r['engine']]=totals.get(r['engine'],0)+int(r['output_tokens'])
assert totals=={'blender':92613,'sculta':88396,'bob':78225},totals
print(f'{verified} manifest hashes verified, 21/21 records match; output totals:',totals)
