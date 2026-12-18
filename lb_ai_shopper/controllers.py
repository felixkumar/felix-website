import os
import re
import time
from decimal import Decimal
from threading import Lock
from collections import OrderedDict

import requests
from odoo import http
from odoo.http import request
from odoo.tools.misc import format_amount
from .engine import ai_terms, choose, local_plan
import logging
_logger = logging.getLogger(__name__)

_buckets = OrderedDict()
_guard = Lock()

def _allow(key, maximum):
    # Per-worker safeguard. Apply a shared proxy limit before public deployment.
    minute = int(time.monotonic() // 60)
    with _guard:
        old, count = _buckets.pop(key, (minute, 0))
        count = count + 1 if old == minute else 1
        _buckets[key] = (minute, count)
        if len(_buckets) > 4096:
            _buckets.popitem(last=False)
        return count <= maximum


def _reply(message):
    return {'message':message, 'products':[], 'mode':'Local'}


class Assistant(http.Controller):
    @http.route('/lb/assistant/ask', type='json', auth='public', methods=['POST'],
                website=True, sitemap=False)
    def ask(self, message='', use_ai=False, token='', **kwargs):
        _logger.warning("========== AI DEBUG START ==========")
        _logger.warning("CONTROLLER FILE: %s", __file__)
        _logger.warning("USE AI: %s", use_ai)
        _logger.warning("USE AI TYPE: %s", type(use_ai))
        _logger.warning("TOKEN AVAILABLE: %s", bool(token))
        _logger.warning(
            "API KEY AVAILABLE: %s",
            bool(os.getenv('LB_SHOPPER_OPENAI_KEY'))
        )
        _logger.warning(
            "PUBLIC USER: %s",
            request.env.user._is_public()
        )
        _logger.warning("========== AI DEBUG END ==========")
        if not isinstance(message, str) or not 2 <= len(message.strip()) <= 180:
            return _reply('Enter a grocery request of 2 to 180 characters.')
        if not _allow(('ip', request.httprequest.remote_addr), 24):
            return _reply('Please wait a minute before trying again.')
        site = request.website
        public = request.env.user._is_public()
        if public:
            if getattr(site, 'ecommerce_access', 'everyone') in ('logged_in', 'logged_in_users'):
                return _reply('Please sign in to browse this shop.')
            for method in ('has_ecommerce_access', '_has_ecommerce_access'):
                check = getattr(site, method, None)
                if callable(check) and not check():
                    return _reply('Please sign in to browse this shop.')
        message = message.strip()
        if re.search(r'\b(allerg\w*|diabet\w*|medic\w*|pregnan\w*|gluten.free)\b',message,re.I):
            return _reply('I cannot verify dietary or medical suitability. Check the product label and ask the store about ingredients.')
        terms, budget = local_plan(message)
        if budget is not None and (budget <= 0 or budget > 10000000):
            return _reply('Enter a positive budget up to 10,000,000.')
        if budget is not None and site.currency_id.name != 'INR' and re.search('₹|rupees|inr|ரூ',message,re.I):
            return _reply('Switch the storefront currency to INR to use a rupee budget.')
        mode = 'Local'
        key = os.getenv('LB_SHOPPER_OPENAI_KEY')
        if use_ai is True:
            mode = 'Local fallback'
            if (key and not public and isinstance(token, str) and token and request.validate_csrf(token)
                    and not re.search(r'@|\d{8,}',message)
                    and _allow(('user', request.env.uid), 5) and _allow(('ai',), 25)):
                try:
                    _logger.info("OPENAI API CALL STARTED")

                    result = ai_terms(
                        message,
                        key,
                        os.getenv('LB_SHOPPER_MODEL', 'gpt-4.1-mini')
                    )

                    if result:
                        terms, mode = result, 'AI + Odoo'

                        _logger.info(
                            "OPENAI RETURNED %s SEARCH TERMS",
                            len(result)
                        )

                except (
                        requests.RequestException,
                        ValueError,
                        KeyError,
                        TypeError,
                        AttributeError
                ) as exc:

                    _logger.warning(
                        "OPENAI REQUEST FAILED: %s",
                        type(exc).__name__
                    )
        if not terms:
            return _reply('Try “milk and biscuits under ₹150” or “breakfast under ₹200”.')
        template = request.env['product.template']
        domain = site.sale_product_domain() + [('is_published', '=', True)]
        groups, cache = [], {}
        currency = site.currency_id
        money = lambda value: format_amount(request.env, float(value), currency)
        for term in terms:
            criteria = [('name','ilike',word) for word in term.split()]
            products = template.search(domain + criteria, order='website_sequence, id', limit=4)
            group = []
            for p in products:
                if p.id not in cache:
                    cache[p.id] = False
                    info = p._get_combination_info()
                    if (not info.get('is_combination_possible') or info.get('prevent_zero_price_sale')
                            or info.get('price') is None or not info.get('product_id')):
                        continue
                    if (info.get('is_storable') and not info.get('allow_out_of_stock_order', True)
                            and info.get('free_qty', 0) <= info.get('cart_qty', 0)):
                        continue
                    value = Decimal(str(currency.round(info['price'])))
                    if value <= 0:
                        continue
                    cache[p.id] = {'id':p.id, 'name':p.name, 'url':p.website_url,
                                   'image':'/web/image/product.template/%s/image_128' % p.id,
                                   'pack':p.lb_pack or '', 'price':money(value), 'value':value,
                                   'options':bool(p.attribute_line_ids)}
                if cache[p.id]:
                    group.append(cache[p.id])
            groups.append(group)
        rows, total = choose(groups, budget)
        if not rows:
            text = 'No matching items in this selection. Try a shorter name or a larger budget.'
        elif budget is not None:
            text = 'Suggested basket · %s of %s. One unit each, before delivery fees.' % (money(total), money(budget))
        else:
            text = 'Here are some matches. Open a product to choose options and order.'
        missing = [name for name, group in zip(terms,groups) if not any(row in group for row in rows)]
        if rows and missing:
            text += ' Not included: ' + ', '.join(missing) + '.'
        return {'mode':mode, 'message':text, 'products':[
            {k:v for k,v in row.items() if k not in ('value','id')} for row in rows]}
