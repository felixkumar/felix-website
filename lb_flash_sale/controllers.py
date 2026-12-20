from odoo import http
from odoo.http import request


class Offers(http.Controller):
    @http.route('/market/offers', type='http', auth='public', website=True, sitemap=True)
    def offers(self, **kw):
        return request.render('lb_flash_sale.offers', {'blocks': request.website._lb_offers(full=True)})
