import logging
from odoo import fields, models, http, _
from odoo.exceptions import UserError
from odoo.http import request
from .policy import classify

_logger = logging.getLogger(__name__)


class Website(models.Model):
    _inherit = 'website'

    lb_order_mode = fields.Selection([
        ('off', 'Normal website ordering'),
        ('audit', 'Diagnostic only — website ordering remains open'),
        ('app', 'App only — block storefront checkout'),
    ], default='off', required=True, string='Order channel')


class Settings(models.TransientModel):
    _inherit = 'res.config.settings'

    lb_order_mode = fields.Selection(related='website_id.lb_order_mode', readonly=False)


class IrHttp(models.AbstractModel):
    _inherit = 'ir.http'

    @classmethod
    def _dispatch(cls, endpoint):
        kind, order_id = classify(request.httprequest.path)
        if kind:
            site = getattr(request, 'website', None) or request.env['website'].get_current_website()
            mode = site.sudo().lb_order_mode
            if mode == 'audit':
                _logger.info('LB channel check | site=%s | route group=%s', site.id, kind)
            if mode == 'app' and kind != 'separate-api':
                blocked = True
                if kind == 'portal':
                    # Do not affect existing confirmed orders or staff quotations.
                    order = request.env['sale.order'].sudo().browse(order_id).exists()
                    blocked = bool(order and order.website_id.id == site.id and order.state in ('draft','sent'))
                if blocked:
                    if endpoint.routing.get('type') == 'json':
                        raise UserError(_('Please place your order in the LB Fresh Basket Android app.'))
                    return request.redirect('/market/order-app', code=303)
        return super()._dispatch(endpoint)


class AppPage(http.Controller):
    @http.route('/market/order-app', type='http', auth='public', website=True,
                methods=['GET'], sitemap=False)
    def landing(self, **kwargs):
        if request.website.lb_order_mode != 'app':
            return request.redirect('/market')
        return request.render('lb_app_orders_only.install_page')
