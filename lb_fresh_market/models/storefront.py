from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    lb_featured = fields.Boolean('Feature on Fresh Basket', index=True)
    lb_badge = fields.Char('Shelf label', size=24, translate=True)
    lb_pack = fields.Char('Pack description', size=48, translate=True)


class Website(models.Model):
    _inherit = 'website'

    def _lb_products(self, featured=False, limit=8, offset=0):
        self.ensure_one()
        domain = self.sale_product_domain() + [('is_published', '=', True)]
        if not featured:
            domain += [('type', '=', 'consu'), ('image_1920', '!=', False)]
        if featured:
            domain += [('lb_featured', '=', True)]
        return self.env['product.template'].search(
            domain, order='lb_featured desc, website_sequence, id',
            limit=limit, offset=offset,
        )

    def _lb_departments(self):
        self.ensure_one()
        return self.env['product.public.category'].search(
            [('website_id', 'in', [False, self.id])], order='sequence, id'
        )

    def _lb_art(self, name):
        """Select the department illustration when no merchant image exists."""
        name = (name or '').casefold()
        for index, terms in enumerate((
            'grocery|groceries|rice|grain|staple|dal|pulse',
            'baby|infant', 'bakery|cake|bread', 'bath|body|soap',
            'biscuit|cookie', 'chocolate|confection', 'cleaning|household',
            'oil|ghee', 'milk|dairy|breakfast', 'detergent|fabric|laundry',
            'dry fruit|nuts', 'feminine|sanitary', 'fruit', 'vegetable',
            'tea|coffee|beverage', 'snack|chips',
        )):
            if any(term in name for term in terms.split('|')):
                return index
        return -1

    def _lb_showcase(self):
        """Prioritize merchant picks, then vary the remaining shelf by department."""
        products = self._lb_products(limit=80)
        selected, remaining, seen = [], [], set()
        for product in products:
            department = product.public_categ_ids[:1].id
            family = tuple((product.name or '').lower().split()[:2])
            if product.lb_featured or (department not in seen and family not in seen):
                selected.append(product.id)
                seen.update((department, family))
            else:
                remaining.append((product.id, family))
            if len(selected) == 10:
                break
        reserve = []
        for product_id, family in remaining:
            if family in seen:
                reserve.append(product_id)
            else:
                selected.append(product_id)
                seen.add(family)
        return products.browse((selected + reserve)[:10])
