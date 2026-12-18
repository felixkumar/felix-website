import json
from odoo.tests import HttpCase, tagged


@tagged('post_install', '-at_install')
class TestAssistant(HttpCase):
    def test_guest_catalogue(self):
        Product = self.env['product.template']
        Product.create({'name':'ZLB238 oats','is_published':True,'list_price':49})
        Product.create({'name':'ZLB238 private','is_published':False,'list_price':9})
        self.assertIn('lb-buddy', self.url_open('/market').text)
        data = json.dumps({'id':1,'jsonrpc':'2.0','method':'call',
                           'params':{'message':'ZLB238','use_ai':True}})
        response = self.url_open('/lb/assistant/ask',data=data,
                                 headers={'Content-Type':'application/json'}).json()
        self.assertNotIn('error', response)
        result = response['result']
        self.assertEqual(result['mode'], 'Local fallback')
        self.assertEqual([p['name'] for p in result['products']], ['ZLB238 oats'])
