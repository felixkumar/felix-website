"""Run with odoo-bin shell using input redirection. Read-only."""
from lxml import etree

View = env['ir.ui.view'].with_context(active_test=False, lang=None)
views = View.search(['|', ('id', '=', 3277), ('key', '=like', 'lb_fresh_market.%')])
for view in views:
    xml = view.arch_db
    status = 'empty'
    if xml:
        try:
            etree.fromstring(xml.encode())
            status = 'parseable'
        except etree.XMLSyntaxError as exc:
            status = str(exc)
    print('VIEW', view.id, view.key, 'active', view.active, 'website', view.website_id.id, status)
for page in env['website.page'].with_context(active_test=False).search([
        '|', ('view_id', 'in', views.ids), ('url', 'in', ['/', '/fresh', '/market'])]):
    print('PAGE', page.id, page.url, 'view', page.view_id.id, 'website', page.website_id.id)
for site in env['website'].search([]):
    print('SITE', site.id, 'homepage', site.homepage_url)
