{
    "name": "LB App Orders Only",
    "version": "18.0.1.0.0",
    "license": "LGPL-3",
    "depends": ["lb_fresh_market"],
    "data": ["views/app.xml"],
    "assets": {"web.assets_frontend": [
        "lb_app_orders_only/static/src/app.css",
        "lb_app_orders_only/static/src/app.js",
    ]},
    "application": True,
    "installable": True,
}
