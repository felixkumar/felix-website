{
    "name": "LB App Promotion",
    "summary": "Google Play banners, QR code and click counts for LB Fresh Basket",
    "version": "18.0.1.0.0",
    "license": "LGPL-3",
    "category": "Website/eCommerce",
    "depends": ["lb_fresh_market"],
    "external_dependencies": {"python": ["qrcode"]},
    "data": ["security/ir.model.access.csv", "views/settings.xml", "views/market.xml"],
    "assets": {"web.assets_frontend": [
        "lb_app_promotion/static/src/app.css",
        "lb_app_promotion/static/src/app.js",
    ]},
    "application": True,
    "installable": True,
}
