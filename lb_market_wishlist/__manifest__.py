{
    "name": "LB Fresh Basket - Wishlist",
    "summary": "Save products from the supermarket, staff picks and breakfast menu",
    "version": "18.0.1.0.1",
    "license": "LGPL-3",
    "depends": ["website_sale_wishlist", "lb_fresh_market"],
    "data": ["views/hearts.xml"],
    "assets": {"web.assets_frontend": [
        "lb_market_wishlist/static/src/hearts.css",
        "lb_market_wishlist/static/src/hearts.js",
    ]},
    "application": True,
    "installable": True,
}
