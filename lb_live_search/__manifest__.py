{
    "name": "LB Fresh Basket - Advanced Live Product Search",
    "summary": "Search groceries and departments directly from the LB header",
    "version": "18.0.1.0.0",
    "license": "LGPL-3",
    "application": True,
    "installable": True,
    "depends": ["lb_fresh_market"],
    "assets": {"web.assets_frontend": [
        "lb_live_search/static/src/search.css",
        "lb_live_search/static/src/search.js",
    ]},
}
