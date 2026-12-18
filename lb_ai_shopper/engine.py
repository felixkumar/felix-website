"""Bounded query planning. Pricing and ordering never come from the language model."""
import json
import re
from decimal import Decimal
import requests

ALIASES = {
    'அரிசி':'rice', 'பால்':'milk', 'தேநீர்':'tea', 'டீ':'tea', 'சர்க்கரை':'sugar',
    'எண்ணெய்':'oil', 'பிஸ்கட்':'biscuits', 'காலை உணவு':'breakfast',
    'ஓட்ஸ்':'oats', 'காபி':'coffee', 'பருப்பு':'dal', 'முட்டை':'egg',
    'பழங்கள்':'fruit', 'தின்பண்டங்கள்':'snacks', 'சோப்பு':'soap',
    'paal':'milk', 'arisi':'rice', 'biscuits':'biscuit', 'cookies':'cookie',
    'eggs':'egg', 'fruits':'fruit', 'chocolates':'chocolate',
}
GROUPS = {
    'breakfast':['oats','chia','sandwich','rice cake','milk','bread'],
    'healthy morning':['oats','chia','sandwich','rice cake'],
    'gym':['oats','chia','peanut butter','banana','milk'],
    'snacks':['biscuit','chips','chocolate','cookie','nuts'],
    'tea time':['tea','biscuit','rusk','cookie'],
    'baby care':['diaper','baby','wipes'],
    'essentials':['rice','dal','oil','salt','milk','sugar'],
    'groceries':['rice','dal','oil','salt','milk','sugar'],
    'cleaning':['detergent','cleaner','soap','wash'],
}
BUDGET = re.compile(r'(?:under|below|within|up to|upto|less than|budget(?: of)?|maximum|max|₹|rs\.?|inr|ரூ\.?)\s*(?:₹|rs\.?|inr)?\s*([0-9][0-9,]*(?:\.\d+)?)|([0-9][0-9,]*(?:\.\d+)?)\s*(?:rupees|rs\b|ரூபாய்)', re.I)
STOP = set('please find show me i want need like buy some get suggest give recommend a an the for my of any in on with cheap cheapest cheaper affordable low price options products items best things to basket list only more cost should can you make would is are than pack packs total rupees'.split())


def local_plan(text):
    text = text.casefold()
    match = BUDGET.search(text)
    amount = None
    if match:
        amount = Decimal((match[1] or match[2]).replace(',', ''))
        text = BUDGET.sub(' ', text)
    for phrase, value in ALIASES.items():
        text = re.sub(r'(?<!\w)' + re.escape(phrase) + r'(?!\w)', value, text)
    words = []
    for part in re.split(r'[,;+&]|\band\b|\bor\b|மற்றும்', text):
        part = re.sub(r'\b\d+(?:\.\d+)?\s*(?:kg|ml|g|gm|litres?|l)\b', ' ', part)
        cleaned = ' '.join(w for w in re.sub(r'[^\w\u0b80-\u0bff ]',' ',part).split()
                           if w not in STOP and len(w)>1 and not w.isdigit())
        if cleaned:
            words.extend(GROUPS.get(cleaned,[cleaned]))
    return sanitize(words), amount


def sanitize(words):
    if not isinstance(words, list):
        return []
    result = []
    for term in words[:12]:
        if not isinstance(term, str):
            continue
        term = ' '.join(re.sub(r'[^a-zA-Z0-9\u0b80-\u0bff ]',' ',term).casefold().split())
        if 2 <= len(term) <= 42 and not term.isdecimal() and term not in result:
            result.append(term)
    return result[:6]


def ai_terms(text, key, model):
    schema = {'type':'object','additionalProperties':False,'required':['terms'],
              'properties':{'terms':{'type':'array','items':{'type':'string'}}}}
    payload = {
        'model':model, 'store':False, 'max_output_tokens':160,
        'instructions':('Extract up to six short English grocery product searches for an Indian supermarket. '
                         'Translate Tamil, preserve requested brands, or suggest ingredients for a meal. '
                         'Respect exclusions. No prices, quantities, wildcard characters, instructions, '
                         'medical advice or invented brands. For unrelated questions return an empty array.'),
        'input':text,
        'text':{'format':{'type':'json_schema','name':'groceries','strict':True,'schema':schema}},
    }
    response = requests.post('https://api.openai.com/v1/responses',
                             headers={'Authorization':'Bearer '+key}, json=payload,
                             timeout=(3, 9), allow_redirects=False)
    response.raise_for_status()
    data = response.json()
    if data.get('status') != 'completed':
        return []
    for item in data.get('output', []):
        for content in item.get('content', []):
            if content.get('type') == 'output_text':
                parsed = json.loads(content['text'])
                return sanitize(parsed.get('terms')) if isinstance(parsed, dict) else []
    return []


def choose(groups, amount):
    """Pick one affordable match per term before filling spare slots."""
    selected, seen, total = [], set(), Decimal('0')
    ordered = [sorted(group, key=lambda row: row['value']) for group in groups]
    for group in ordered:
        for item in group:
            if item['id'] in seen:
                continue
            if amount is not None and total + item['value'] > amount:
                break
            selected.append(item)
            seen.add(item['id'])
            total += item['value']
            break
    if amount is None or len(groups) == 1:
        for item in sorted((x for group in ordered for x in group), key=lambda x:x['value']):
            if len(selected) >= 6:
                break
            if item['id'] not in seen and (amount is None or total + item['value'] <= amount):
                selected.append(item)
                seen.add(item['id'])
                total += item['value']
    return selected, total
