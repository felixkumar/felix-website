import base64
from pathlib import Path
from odoo.tests import HttpCase, tagged


@tagged('post_install', '-at_install')
class TestMarket(HttpCase):
    def test_storefront(self):
        product = self.env['product.template'].create({
            'image_1920': base64.b64encode((Path(__file__).parents[1] / 'static/src/basket.webp').read_bytes()),
            'name': 'LB Test Rice 8127', 'list_price': 79.0,
            'is_published': True, 'lb_featured': True, 'lb_pack': '1 kg bag',
            'website_sequence': -100000,
        })
        for url in ['/market', '/fresh/picks', '/fresh/departments', '/fresh']:
            response = self.url_open(url)
            self.assertEqual(response.status_code, 200, url)
            if url == '/fresh':
                self.assertTrue(response.url.rstrip('/').endswith('/market'), response.url)
            if url in ['/market', '/fresh/picks', '/fresh']:
                self.assertIn(product.name, response.text)
                self.assertIn('1 kg bag', response.text)
                self.assertIn('lb-basket-control', response.text)
        product.is_published = False
        self.assertNotIn(product.name, self.url_open('/fresh/picks').text)
