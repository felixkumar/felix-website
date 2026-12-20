from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    lb_produce_kind = fields.Selection([
        ('fruit', 'Fruits'), ('veg', 'Vegetables'), ('hide', 'Exclude from produce')
    ], string="Produce display", copy=False,
        help="Leave blank to use the product's online category.")


class Website(models.Model):
    _inherit = "website"

    def _lb_produce_selection(self, only=None, offset=0, limit=32):
        self.ensure_one()
        if self.env.user._is_public():
            if getattr(self, 'ecommerce_access', '') in ('logged_in', 'logged_in_users'):
                return []
            check = getattr(self, 'has_ecommerce_access', None)
            if callable(check) and not check():
                return []
        categories = self.env['product.public.category'].with_context(lang='en_US').search(
            [('website_id', 'in', [False, self.id])])
        base = self.sale_product_domain() + [('is_published', '=', True)]
        groups = []
        seen = set()
        for kind, names in [
            ('fruit', {'fruit', 'fruits', 'fresh fruits', 'fresh fruit', 'பழங்கள்'}),
            ('veg', {'vegetable', 'vegetables', 'fresh vegetables', 'veggies', 'காய்கறிகள்'}),
        ]:
            if only and kind != only:
                continue
            roots = categories.filtered(lambda c: c.name.strip().casefold() in names)
            domain = [('lb_produce_kind', '=', kind)]
            if roots:
                domain = ['|'] + domain + ['&', ('lb_produce_kind', '=', False),
                                          ('public_categ_ids', 'child_of', roots.ids)]
            products = self.env['product.template'].search(
                base + domain + [('id', 'not in', list(seen))],
                order='lb_produce_kind asc, website_sequence, id', offset=offset, limit=limit)
            seen.update(products.ids)
            groups.append([(p, kind) for p in products])
        return [g[i] for i in range(limit) for g in groups if i < len(g)][:limit]

    def _lb_remaining_shelf(self, items, produce_ids):
        keep = [p.id for p in items if p.id not in produce_ids]
        if len(keep) < len(items):
            pool = self._lb_products(limit=len(items) + len(produce_ids))
            keep.extend([p.id for p in pool if p.id not in produce_ids and p.id not in keep])
        return self.env['product.template'].browse(keep[:len(items)])
