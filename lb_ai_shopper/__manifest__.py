{
    "name": "LB Fresh Basket - AI Shopping Assistant",
    "version": "18.0.1.0.0",
    "summary": "Grocery recommendations and budget baskets with optional AI query interpretation",
    "license": "LGPL-3",
    "depends": ["lb_fresh_market"],
    "external_dependencies": {"python": ["requests"]},
    "data": ["views/widget.xml"],
    "assets": {"web.assets_frontend": [
        "lb_ai_shopper/static/src/assistant.css",
        "lb_ai_shopper/static/src/assistant.js",
    ]},
    "installable": True,
    "application": True,
}
