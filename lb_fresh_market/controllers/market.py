from odoo import http
from odoo.http import request


class Market(http.Controller):
    @http.route('/', type='http', auth='public', website=True, sitemap=False)
    def legacy_home(self, **kw):
        # Avoid website.page fallback and keep existing bookmarks working.
        return request.redirect('/market', code=302)

    @http.route("/market", type="http", auth="public", website=True)
    def market(self, **kw):
        return request.render("lb_fresh_market.market", {
            "items": request.website._lb_showcase(),
            "categories": request.website._lb_departments().filtered(lambda c: not c.parent_id)[:18],
        })

    @http.route('/fresh/departments', type='http', auth='public', website=True)
    def departments(self, **kw):
        return request.render('lb_fresh_market.departments', {
            'departments': request.website._lb_departments(),
        })

    @http.route(['/fresh/picks', '/fresh/picks/page/<int:page>'],
                type='http', auth='public', website=True, sitemap=False)
    def picks(self, page=1, **kw):
        try:
            page = int(page)
        except (ValueError, TypeError):
            return request.not_found()
        if not 1 <= page <= 10000:
            return request.not_found()
        products = request.website._lb_products(True, 13, (page - 1) * 12)
        if page > 1 and not products:
            return request.not_found()
        return request.render('lb_fresh_market.picks', {
            'items': products[:12], 'has_next': len(products) > 12, 'page_no': page,
        })
