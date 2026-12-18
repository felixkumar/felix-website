from pathlib import Path
import sys
from unittest.mock import Mock
from decimal import Decimal
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.modules['requests'] = Mock()
import engine as e

for text, tags, amount in [
    ('Breakfast under ₹200', ['oats','chia','sandwich','rice cake','milk','bread'], 200),
    ('Tea and biscuits under ₹150', ['tea','biscuit'], 150),
    ('அரிசி மற்றும் பால்', ['rice','milk'], None),
    ('Milk, sugar & rice within Rs. 1,000', ['milk','sugar','rice'], 1000),
    ('milk 500ml', ['milk'], None),
    ('பால் ரூ. 80', ['milk'], 80),
    ('tea under 35.50', ['tea'], 35.5),
    ('%_\\', [], None),
]:
    actual = e.local_plan(text)
    assert actual == (tags, amount), (text, actual)
def row(i,n):
    return {'id':i,'value':Decimal(n)}
groups=[[row(1,89),row(2,99)],[row(1,89),row(3,79)],[row(4,59)]]
for n in range(301):
    picked, total=e.choose(groups, Decimal(n))
    assert total<=n and len({x['id'] for x in picked})==len(picked)
assert e.choose(groups,Decimal(200))[1]==168
e.requests.post.return_value.json.return_value={'status':'completed','output':[{'content':[{'type':'output_text','text':'{"terms":["Milk","milk","%","rice"]}'}]}]}
assert e.ai_terms('sample','test','test') == ['milk','rice']
assert e.requests.post.call_args.kwargs['json']['store'] is False
print('Query, translation, 301 budget checks and mocked AI response passed')
