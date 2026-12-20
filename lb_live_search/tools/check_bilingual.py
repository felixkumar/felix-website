import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lexicon import build_index, normalize, GROUPS

def check(name, query, tamil='', aliases='', pack=''):
    idx = build_index(name,tamil,aliases,pack)
    assert all(normalize(t) in idx for t in query.split()), (name, query, idx)

for group in GROUPS:
    check(group[0], ' '.join(group))
    check(group[1], group[0])
for query in ('பொன்னி rice','arisi 5 kg','அரிசி 5கிலோ','ponni 5kg','puzhungal'):
    check('Ponni Rice 5 KG',query, aliases='puzhungal')
check('Fresh Milk','பால் 500ml',pack='500 ml')
check('Fresh Milk','paal 500மிலி',pack='500 ml')
check('Aavin', 'ஆவின்', tamil='ஆவின் பால்')
check('Tea', 'டீ')
assert 'அரிசி' not in build_index('Price tag')
assert 'டீ' not in build_index('Steak')
print(len(GROUPS),'groups; forward, reverse, mixed, pack, custom and boundary checks passed')
