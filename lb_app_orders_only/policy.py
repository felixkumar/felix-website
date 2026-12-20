import re

# Match resolved Odoo route paths, including language prefixes.
PREFIX = r'^/(?:[a-zA-Z]{2,3}(?:[-_][a-zA-Z0-9]{2,8})?/)?'
SHOP = re.compile(PREFIX + r'shop/(cart|checkout|address|confirm_order|payment|extra_info|express_checkout|update_carrier|carrier_rate_shipment|payment_token|delivery_method|update_shipping|update_address|wishlist/add_to_cart)(?:/|$)')
EXTRA = re.compile(PREFIX + r'(?:lb/smart-cart/state|shop/(?:product/)?(?:add_to_cart|quick_add|buy_now)|website_sale/(?:cart|checkout|payment))(?:/|$)')
PORTAL = re.compile(PREFIX + r'my/orders/(\d+)/(?:accept|transaction)(?:/|$)')
API = re.compile(PREFIX + r'api/(?:v\d+/)?(?:sale|order|orders|cart|checkout)(?:/|$)')


def classify(path):
    path = re.sub('/+', '/', path).rstrip('/')
    match = SHOP.match(path)
    if match:
        return match.group(1), None
    if EXTRA.match(path):
        return 'basket', None
    match = PORTAL.match(path)
    if match:
        return 'portal', int(match.group(1))
    if API.match(path):
        return 'separate-api', None
    return None, None
