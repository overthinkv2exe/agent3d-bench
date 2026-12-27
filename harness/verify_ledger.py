"""Verify sanitized usage ledger against the published per-run records."""
from pathlib import Path
import csv, json, collections
root=Path(__file__).resolve().parents[1]
groups=collections.defaultdict(list)
with (root/'results'/'usage_ledger.csv').open(newline='',encoding='utf-8') as f:
    for row in csv.DictReader(f): groups[row['run_id']].append(row)
assert len(groups)==21
for p in sorted((root/'runs').glob('*/result.json')):
    r=json.loads(p.read_text(encoding='utf-8')); rows=groups.pop(r['run_id'])
    assert len(rows)==r['api_responses']
    assert [int(x['response_index']) for x in rows]==list(range(1,len(rows)+1))
    for k,v in r['tokens'].items(): assert sum(int(x[k]) for x in rows)==v,(r['run_id'],k)
    assert r['tokens']['output']==r['crosscheck']['modelUsage_output']
assert not groups
print('21/21 per-run ledgers verified')
