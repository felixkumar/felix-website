{
    "name": "LB Fresh Basket Smart Search",
    "version": "18.0.1.0.0",
    "license": "LGPL-3",
    "category": "Website/eCommerce",
    "depends": ["lb_live_search"],
    "assets": {"web.assets_frontend": [
        ("replace", "lb_live_search/static/src/search.js", "lb_smart_search/static/src/smart.js"),
        "lb_smart_search/static/src/smart.css",
    ]},
    "installable": True,
}
