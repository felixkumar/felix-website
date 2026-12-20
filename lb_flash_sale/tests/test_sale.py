from datetime import timedelta
from odoo import fields
from odoo.exceptions import UserError, ValidationError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestSale(TransactionCase):
    def setUp(self):
        super().setUp()
        self.site = self.env['website'].search([('company_id', '=', self.env.company.id)], limit=1)
        self.pl = self.env['product.pricelist'].create({
            'name': 'LB Test Web', 'website_id': self.site.id,
            'currency_id': self.env.company.currency_id.id,
        })
        self.product = self.env['product.template'].create({
            'name': 'LB Sample', 'list_price': 100, 'sale_ok': True,
        })
        self.now = fields.Datetime.now()
        self.values = {
            'name': 'LB Test', 'website_id': self.site.id, 'discount': 10,
            'date_start': self.now - timedelta(hours=1),
            'date_end': self.now + timedelta(hours=1),
            'pricelist_id': self.pl.id, 'product_ids': [(6, 0, self.product.ids)],
        }

    def test_rule_lifecycle(self):
        sale = self.env['lb.flash.sale'].create(self.values)
        sale.action_schedule()
        self.assertEqual(sale.phase, 'live')
        variant = self.product.product_variant_id
        price, rule = self.pl._get_product_price_rule(variant, 1.0, date=self.now)
        self.assertEqual(rule, sale.rule_ids.id)
        self.assertAlmostEqual(price, 80)
        for hours in (-2, 2):
            price, _rule = self.pl._get_product_price_rule(variant, 1.0, date=self.now + timedelta(hours=hours))
            self.assertAlmostEqual(price, 100)
        with self.assertRaises(UserError):
            sale.copy().action_schedule()
        sale.action_stop()
        self.assertFalse(sale.rule_ids)
        self.assertAlmostEqual(self.pl._get_product_price_rule(variant, 1.0, date=self.now)[0], 100)

    def test_invalid(self):
        for discount in (-1, 0, 100):
            with self.assertRaises(ValidationError):
                self.env['lb.flash.sale'].create(dict(self.values, discount=discount))
