from odoo import http
from .lexicon import normalize
from odoo.http import request
from odoo.tools.misc import format_amount


def _terms(value):
    if not isinstance(value, str) or len(value) > 80:
        return []
    # Do not allow LIKE wildcard queries to expand to the entire catalogue.
    text = ' '.join(value.translate(str.maketrans({'%': ' ', '_': ' ', '\\': ' '})).split())
    if len(text) < 2 or not any(c.isalnum() for c in text):
        return []
    return list(dict.fromkeys(text.split()))[:6]


class LiveSearch(http.Controller):
    @http.route('/lb/live-search/suggest', type='json', auth='public',
                website=True, methods=['POST'], sitemap=False)
    def suggest(self, query='', **kwargs):
        site = request.website
        result = {'products': [], 'categories': []}
        terms = _terms(query)
        if not terms:
            return result
        if request.env.user._is_public():
            if getattr(site, 'ecommerce_access', 'everyone') in ('logged_in', 'logged_in_users'):
                return result
            for name in ('has_ecommerce_access', '_has_ecommerce_access'):
                check = getattr(site, name, None)
                if callable(check) and not check():
                    return result

        def filters(index):
            domain = []
            for term in terms:
                normal = normalize(term)
                if normal:
                    domain.extend(['|', ('name', 'ilike', term), (index, 'ilike', normal)])
                else:
                    domain.append(('name', 'ilike', term))
            return domain
        categories = request.env['product.public.category'].search(
            [('website_id', 'in', [False, site.id])] + filters("lb_category_index"),
            order='sequence, id', limit=3)
        result['categories'] = [
            {'name': c.name, 'url': '/shop/category/%d' % c.id}
            for c in categories
        ]
        products = request.env['product.template'].search(
            site.sale_product_domain() + [('is_published', '=', True)] + filters("lb_search_index"),
            order='website_sequence, id', limit=6)
        for product in products:
            info = product._get_combination_info()
            price = ''
            if (info.get('is_combination_possible') and not info.get('prevent_zero_price_sale')
                    and info.get('price') is not None):
                price = format_amount(request.env, info['price'], site.currency_id)
            result['products'].append({
                'name': product.name, 'pack': ' · '.join(x for x in (product.lb_tamil_name, product.lb_pack) if x and x != product.name),
                'url': product.website_url, 'price': price,
                'options': bool(product.attribute_line_ids),
                'image': '/web/image/product.template/%d/image_128' % product.id,
            })
        return result
