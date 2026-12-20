{
    "name": "LB Fresh Basket - Offers and Flash Sales",
    "version": "18.0.1.0.0",
    "summary": "Schedule timed percentage offers using native Odoo pricelist rules",
    "license": "LGPL-3",
    "depends": ["lb_fresh_market", "website_sale", "sales_team"],
    "data": ["security/access.xml", "security/ir.model.access.csv", "views/backend.xml", "views/store.xml"],
    "assets": {"web.assets_frontend": ["lb_flash_sale/static/src/offers.css", "lb_flash_sale/static/src/timer.js"]},
    "uninstall_hook": "uninstall_hook",
    "installable": True,
    "application": True,
}
