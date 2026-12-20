"""Offline grocery synonym groups. Index whole phrases to avoid rice matching price."""
import re
import unicodedata

DATA = """
rice|அரிசி|arisi|arisee
ponni|பொன்னி
basmati|பாஸ்மதி|பாசுமதி|basmathi
millet|millets|சிறுதானியம்|siruthaniyam
ragi|கேழ்வரகு|ராகி|kelvaragu|kezhvaragu
wheat|கோதுமை|gothumai|kothumai
atta|ஆட்டா|கோதுமை மாவு|aata
flour|மாவு|maavu
maida|மைதா
rava|sooji|semolina|ரவை|rawa|ravai
poha|flattened rice|அவல்|aval
oats|oatmeal|ஓட்ஸ்
dal|dhal|dall|dhall|lentils|பருப்பு|paruppu|parupu
toor|tuvar|துவரம்|துவரம்பருப்பு|thuvaram
urad|உளுந்து|ulundhu|ulundu
moong|பாசிப்பருப்பு|paasi|பாசி
chana|chickpea|chickpeas|கொண்டைக்கடலை|kondakadalai
sugar|சர்க்கரை|சீனி|sakkarai|sarkarai|seeni
jaggery|வெல்லம்|vellam
salt|உப்பு|uppu
oil|oils|எண்ணெய்|எண்ணை|ennai|enney
groundnut|peanut|peanuts|வேர்க்கடலை|நிலக்கடலை|verkadalai|nilakadalai
sunflower|சூரியகாந்தி|sooriyakanthi
sesame|gingelly|எள்|ellu
gingelly oil|sesame oil|நல்லெண்ணெய்|nallennai
coconut|தேங்காய்|thengai|thenga
milk|பால்|paal|pal
curd|yogurt|yoghurt|தயிர்|thayir|thair
buttermilk|மோர்|mor|more
butter|வெண்ணெய்|vennai
ghee|நெய்|nei|ney
paneer|பனீர்|பன்னீர்
cheese|சீஸ்
egg|eggs|முட்டை|muttai|mutta
bread|பிரெட்|ரொட்டி|rotti
tea|தேநீர்|டீ|தேயிலை|theneer|theeneer|chai
coffee|காபி|காப்பி|kaapi|kapi
biscuit|biscuits|பிஸ்கட்|பிஸ்கெட்|biskut
cookie|cookies|குக்கீஸ்
rusk|ரஸ்க்
cake|cakes|கேக்
chocolate|chocolates|சாக்லேட்|சாக்லெட்|chocklet
snack|snacks|தின்பண்டம்|தின்பண்டங்கள்|நொறுக்குத்தீனி
chips|சிப்ஸ்
noodles|நூடுல்ஸ்
honey|தேன்|then
chia|சியா
sandwich|சாண்ட்விச்
breakfast|காலை உணவு|kaalai unavu
fruit|fruits|பழம்|பழங்கள்|pazham|palangal
vegetable|vegetables|காய்கறி|காய்கறிகள்|kaikari|kaaikari
tomato|tomatoes|தக்காளி|thakkali|takkali
onion|onions|வெங்காயம்|vengayam
potato|potatoes|உருளைக்கிழங்கு|உருளை|urulai|urulaikilangu
carrot|carrots|கேரட்
beans|பீன்ஸ்
brinjal|eggplant|கத்திரிக்காய்|கத்தரிக்காய்|kathirikai
drumstick|முருங்கைக்காய்|murungakkai
cucumber|வெள்ளரிக்காய்|vellarikkai
garlic|பூண்டு|poondu
ginger|இஞ்சி|inji
coriander|கொத்தமல்லி|kothamalli
mint|புதினா|pudina
banana|bananas|வாழைப்பழம்|வாழை|vazhaipazham|valaipalam
apple|apples|ஆப்பிள்
mango|mangoes|மாம்பழம்|mampazham
orange|oranges|ஆரஞ்சு
lemon|lemons|எலுமிச்சை|elumichai
grapes|திராட்சை|thiratchai
pomegranate|மாதுளை|mathulai
watermelon|தர்பூசணி|tharpoosani
nuts|நட்ஸ்|கொட்டைகள்
almond|almonds|badam|பாதாம்
cashew|cashews|முந்திரி|mundhiri|munthiri
dates|பேரிச்சம்பழம்|perichampazham
raisin|raisins|உலர் திராட்சை
turmeric|மஞ்சள்|manjal
chilli|chili|chillies|மிளகாய்|milagai
pepper|மிளகு|milagu
mustard|கடுகு|kadugu
cumin|jeera|சீரகம்|seeragam
tamarind|புளி|puli
masala|மசாலா
sambar|சாம்பார்|sambhar
idli|idly|இட்லி
dosa|தோசை|dosai
soap|சோப்பு|சோப்|soppu
shampoo|ஷாம்பு|ஷாம்பூ
toothpaste|பற்பசை|பேஸ்ட்|parpasai
toothbrush|பல் துலக்கி|பிரஷ்
detergent|சலவை|salavai
cleaning|சுத்தம்|சுத்தப்படுத்துதல்
diaper|diapers|டயப்பர்
baby|குழந்தை|kulanthai|kuzhanthai
pad|pads|நாப்கின்|napkin
water|தண்ணீர்|நீர்|thanneer
groceries|grocery|மளிகை|maligai
"""
GROUPS = tuple(tuple(line.split('|')) for line in DATA.strip().splitlines())
PACK = re.compile(r'(?<![a-z0-9])(\d+(?:\.\d+)?)\s*(kg|kgs|kilogram|கிலோ|kilo|ml|மிலி|litre|liter|ltr|l|லிட்டர்|gm|gms|gram|g|கிராம்)(?![a-z])')
UNITS = ('kg kgs kilogram கிலோ kilo','ml மிலி','litre liter ltr l லிட்டர்','gm gms gram g கிராம்')


def normalize(value):
    text = unicodedata.normalize('NFC', value or '').casefold()
    return ' '.join(re.sub(r'[^\w\u0b80-\u0bff.]+|_', ' ', text).split())


def build_index(*values):
    text = ' '.join(normalize(v) for v in values if v)
    words = ' ' + text.replace('.', ' ') + ' '
    parts = [text]
    for group in GROUPS:
        if any(' ' + alias + ' ' in words for alias in group):
            parts.extend(group)
    for quantity, unit in PACK.findall(text):
        units = next(g.split() for g in UNITS if unit in g.split())
        parts.extend(quantity + u for u in units)
        parts.extend(quantity + ' ' + u for u in units)
    return ' '.join(dict.fromkeys(parts))
