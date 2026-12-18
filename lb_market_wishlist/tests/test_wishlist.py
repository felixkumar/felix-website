import json
from odoo.tests import HttpCase, tagged


@tagged('post_install', '-at_install')
class TestMarketWishlist(HttpCase):
    def test_guest_round_trip(self):
        product = self.env['product.template'].create({
            'name': 'Test LB wishlist item', 'list_price': 42,
            'sale_ok': True, 'is_published': True,
        })
        variant = product.product_variant_id.id
        self.assertIn('lb-saved-link', self.url_open('/market').text)

        def rpc(url, **params):
            reply = self.url_open(url, headers={'Content-Type': 'application/json'}, data=json.dumps({'jsonrpc': '2.0', 'method': 'call',
                                             'id': 1, 'params': params})).json()
            self.assertNotIn('error', reply)
            return reply['result']

        state = '/lb/wishlist/state'
        self.assertNotIn(str(variant), rpc(state))
        rpc('/shop/wishlist/add', product_id=variant)
        wish = rpc(state)[str(variant)]
        self.assertIn(product.name, self.url_open('/shop/wishlist').text)
        rpc('/shop/wishlist/remove/%s' % wish)
        self.assertNotIn(str(variant), rpc(state))
