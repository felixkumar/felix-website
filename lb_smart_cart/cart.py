from odoo import fields, models, http
from odoo.http import request
from odoo.tools.misc import format_amount


class Website(models.Model):
    _inherit = 'website'

    lb_cart_goal = fields.Float(string="Delivery threshold in INR", default=0.0)
    lb_cart_terms = fields.Char(string="Eligibility note", size=160)
    lb_cart_manual = fields.Boolean(string="Open only from basket")


class Settings(models.TransientModel):
    _inherit = 'res.config.settings'

    lb_cart_goal = fields.Float(related='website_id.lb_cart_goal', readonly=False)
    lb_cart_terms = fields.Char(related='website_id.lb_cart_terms', readonly=False)
    lb_cart_manual = fields.Boolean(related='website_id.lb_cart_manual', readonly=False)


class Basket(http.Controller):
    @http.route('/lb/smart-cart/state', type='json', auth='public', website=True,
                methods=['POST'], sitemap=False)
    def state(self, **kwargs):
        site = request.website
        order = site.sale_get_order()
        if not order or order.state != 'draft' or order.website_id.id != site.id:
            return {'lines': [], 'count': 0}
        currency = order.currency_id

        def money(value):
            return format_amount(request.env, value, currency)

        visible = order.website_order_line.filtered(lambda l: not l.display_type and l.product_id)
        charges = order.order_line.filtered(lambda l: not l.display_type and getattr(l, 'is_delivery', False))
        items = visible - charges
        subtotal = currency.round(sum(items.mapped('price_total')))
        data = dict(count=order.cart_quantity, total=money(order.amount_total),
                    subtotal=money(subtotal), delivery=money(sum(charges.mapped('price_total'))) if charges else '',
                    lines=[], suggestions=[])
        for line in items:
            product = line.product_id
            qty = line.product_uom_qty
            editable = (not line.linked_line_id and product.type == 'consu' and qty > 0
                        and float(qty).is_integer() and not getattr(line, 'is_reward_line', False)
                        and not getattr(line, 'combo_item_id', False)
                        and not getattr(line, 'linked_line_ids', False))
            data['lines'].append({
                'id': line.id, 'pid': product.id, 'name': line.name or product.display_name,
                'image': '/web/image/product.product/%d/image_128' % product.id,
                'qty': qty, 'amount': money(line.price_total), 'editable': bool(editable),
            })
        goal = currency.round(site.lb_cart_goal)
        if goal > 0 and currency.name == 'INR' and items:
            # Conservative estimate. Ignore positive service lines and deduct discounts.
            basis = max(0.0, currency.round(sum(l.price_total for l in order.order_line
                if not l.display_type and l not in charges and
                (l.price_total < 0 or (l in items and l.product_id.type == 'consu')))))
            gap = max(0.0, currency.round(goal - basis))
            data['goal'] = dict(percent=min(100, basis * 100 / goal), amount=money(goal),
                                remaining=money(gap) if gap else '', basis=money(basis),
                                note=site.lb_cart_terms or '')
        if items:
            excluded = set(items.product_id.product_tmpl_id.ids)
            for product in site._lb_products(limit=12):
                if product.id in excluded:
                    continue
                data['suggestions'].append({
                    'name': product.name, 'url': product.website_url,
                    'image': '/web/image/product.template/%d/image_128' % product.id,
                })
                if len(data['suggestions']) == 3:
                    break
        return data
