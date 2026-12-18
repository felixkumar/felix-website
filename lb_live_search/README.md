# LB Live Search for Odoo 18

Install beside lb_fresh_market on a staging copy. Extract into custom_addons, restart Odoo, update Apps List and install LB Fresh Basket - Advanced Live Product Search. Hard-refresh /market. No edits to the header XML are required. Both the original V5 header and the later custom header use the same search field. Applies to /market, /fresh/picks and /fresh/departments. Standard /shop and the Android app are unchanged.

Type 2–80 characters. The server matches up to six words in any order against product and department names, in the current language. It uses the current website's published sale products and its category list. No sudo, no saved search history. Up to six product suggestions and three departments are returned. Existing lb_pack labels appear when set. Configurable items display the default combination price. The customer chooses options on the product page. These are name matches, without spelling correction, SKU search or transliteration. Standard Odoo search may rank or match differently.

Use ↑ and ↓ to highlight, Enter to open, Escape to dismiss. Without a highlighted suggestion, submit goes to /shop. A failed lookup leaves ordinary search available. The dropdown does not change the cart. A separate preview uses local sample data only.

Test guest, portal, restricted-shop, website-specific publication, currency, tax and customer pricelist behavior before going live. If you have custom shop access rules beyond standard publication and website access, apply those to the suggestion route as well. Run the included simulated tests with node tools/check.js and the Odoo test on a disposable public shop database with your normal configuration.

    ./odoo-bin -c odoo.conf -d TEST_DB -i lb_live_search --test-enable --test-tags /lb_live_search --stop-after-init

Uninstall lb_live_search to restore the unchanged header.
