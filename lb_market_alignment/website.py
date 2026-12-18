from odoo import models


class Website(models.Model):
    _inherit = 'website'

    def _lb_showcase(self):
        site = self.with_context(lb_home_essentials=True)
        return super(Website, site)._lb_showcase().with_env(self.env)

    def _lb_products(self, featured=False, limit=8, offset=0):
        self.ensure_one()
        if self.env.context.get('lb_home_essentials') and not featured:
            category = self.env.ref('lb_healthy_morning.morning', raise_if_not_found=False)
            if category and (not category.website_id or category.website_id == self):
                return self.env['product.template'].search(
                    self.sale_product_domain() + [
                        ('is_published', '=', True), ('type', '=', 'consu'),
                        ('image_1920', '!=', False),
                        ('public_categ_ids', 'not in', [category.id]),
                    ],
                    order='lb_featured desc, website_sequence, id',
                    limit=limit, offset=offset,
                )
        return super()._lb_products(featured=featured, limit=limit, offset=offset)
