{
    "name": "LB Fresh Basket - Tamil and English Live Search",
    "summary": "Search groceries and departments directly from the LB header",
    "version": "18.0.2.0.0",
    "license": "LGPL-3",
    "application": True,
    "installable": True,
    "depends": ["lb_fresh_market"],
    "data": ["views/product.xml"],
    "assets": {"web.assets_frontend": [
        "lb_live_search/static/src/search.css",
        "lb_live_search/static/src/search.js",
    ]},
}
