{
    "name": "LB Photo Shopping",
    "version": "18.0.1.0.0",
    "category": "Website/eCommerce",
    "license": "LGPL-3",
    "depends": ["lb_live_search", "lb_fresh_market"],
    "data": ["views/photo.xml"],
    "assets": {"web.assets_frontend": [
        "lb_photo_shopping/static/src/photo.css",
        "lb_photo_shopping/static/src/photo.js",
    ]},
    "application": True,
    "installable": True,
}
