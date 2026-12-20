import json
from odoo.tests import HttpCase, tagged


@tagged('post_install', '-at_install')
class LiveSearchTest(HttpCase):
    def suggest(self, query):
        result = self.url_open('/lb/live-search/suggest', headers={
            'Content-Type': 'application/json',
        }, data=json.dumps(dict(jsonrpc='2.0', method='call', id=1,
                               params={'query': query}))).json()
        self.assertNotIn('error', result)
        return result['result']

    def test_public_suggestions(self):
        self.url_open('/market')
        model = self.env['product.template']
        model.create({'name': 'ZLB792 Brown Rice', 'list_price': 75, 'is_published': True})
        model.create({'name': 'ZLB792 Private Rice', 'is_published': False})
        data = self.suggest('rice ZLB792')
        self.assertEqual([x['name'] for x in data['products']], ['ZLB792 Brown Rice'])
        self.assertTrue(data['products'][0]['price'])
        for term in ('_', '%_', 'a', 'a' * 81):
            self.assertEqual(self.suggest(term), {'products': [], 'categories': []})

    def test_bilingual(self):
        self.url_open('/market')
        model = self.env['product.template']
        p = model.create({'name': 'XLB457 Ponni Rice 5kg', 'is_published': True,
                          'lb_tamil_name':'பொன்னி அரிசி','lb_search_aliases':'puzhungal'})
        model.create({'name':'XLB457 Hidden Rice', 'is_published':False})
        for term in ('அரிசி', 'arisi', 'பொன்னி rice', '5கிலோ', 'puzhungal'):
            self.assertEqual([p.name], [r['name'] for r in self.suggest('XLB457 ' + term)['products']])
        self.assertIn(p.name, self.url_open('/shop?search=XLB457+arisi').text)
        p.lb_search_aliases = 'parboiled'
        self.assertFalse(self.suggest('XLB457 puzhungal')['products'])
