from odoo import http
from odoo.http import request


class ProduceCatalogue(http.Controller):
    @http.route('/market/produce', type='http', auth='public', website=True, sitemap=False)
    def produce_page(self, kind='fruit', page='1', **kwargs):
        if kind not in ('fruit', 'veg') or not isinstance(page, str) or not page.isdecimal() or len(page)>5 or int(page)<1:
            return request.not_found()
        page = int(page)
        size = 24
        rows = request.website._lb_produce_selection(kind, (page-1)*size, size+1)
        if not rows and page>1:
            return request.not_found()
        return request.render('lb_fresh_produce.catalogue', {
            'catalogue_kind': kind, 'produce': rows[:size], 'page_no': page,
            'has_next': len(rows)>size,
        })
