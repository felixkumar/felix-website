from odoo import api, fields, models
from .lexicon import build_index


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    lb_tamil_name = fields.Char(string='Tamil name', size=180)
    lb_search_aliases = fields.Char(string='Extra search names', size=400)
    lb_search_index = fields.Text(compute='_lb_compute_search_index', store=True, index='trigram')

    @api.depends('name', 'lb_tamil_name', 'lb_search_aliases', 'lb_pack')
    def _lb_compute_search_index(self):
        for product in self.with_context(lang='en_US'):
            product.lb_search_index = build_index(product.name, product.lb_tamil_name,
                                                   product.lb_search_aliases, product.lb_pack)

    @api.model
    def _search_get_detail(self, website, order, options):
        detail = super()._search_get_detail(website, order, options)
        detail['search_fields'] = list(dict.fromkeys(list(detail['search_fields']) + ['lb_search_index']))
        return detail


class ProductPublicCategory(models.Model):
    _inherit = 'product.public.category'

    lb_category_index = fields.Text(compute='_lb_compute_category_index', store=True)

    @api.depends('name')
    def _lb_compute_category_index(self):
        for category in self.with_context(lang='en_US'):
            category.lb_category_index = build_index(category.name)
