# LB Fresh Basket 18.0.5.0.0

This is the complete source of an Odoo 18 website_sale extension. Keep the standard Odoo addons and your existing base theme. The module does not include the Odoo distribution, your product database or external delivery and payment integrations.

## Fallback rendering fix
The /fresh controller takes precedence over the old website.page. Fresh installs no longer create that page. Existing noupdate records are left in the database. Use /market for the website Homepage URL. Back up any previous page edits for manual transfer.

For diagnosis run the following from the Odoo source root. The script only reads metadata. Replace the database and config as needed.

    ./odoo-bin shell -c odoo.conf -d do_ob < custom_addons/lb_fresh_market/tools/check_views.py

## Upgrade from either earlier ZIP
Back up your staging database, filestore and old code. Stop the staging service, replace custom_addons/lb_fresh_market with the folder in this archive, then start the service. Keep only one copy in addons_path. The manifest must be directly inside lb_fresh_market. Enable developer mode, update the Apps List and choose Upgrade for LB Fresh Basket if already installed, or install it for a fresh database. Refresh frontend assets with a hard reload.

For a command-line upgrade with the service stopped, run as the Odoo service user, adjusting the binary, config and database to your staging instance.

    ./odoo-bin -c /path/to/odoo.conf -d STAGING_DB -u lb_fresh_market --stop-after-init

Use -i instead of -u for initial installation. Restart the service afterward. Changing files and restarting alone will not create the product columns or database views.

## Storefront
- /market is the new landing route. Add a Website menu entry for /market and set the website Homepage URL to /market after testing. Keep the old homepage URL for rollback. The /fresh route now sends a temporary redirect to /market. The previous page layout is bypassed.
- /fresh/departments lists eCommerce categories. Add category images, assign products and publish them. Search within the directory or use the main search for Odoo product results.
- /fresh/picks shows up to 12 featured products per page. Open a product template and use the Fresh Basket tab to feature it, set a short label and enter the pack description. The homepage prioritizes featured products and fills remaining positions using website sequence. Flags are shared across websites. Publication and product website restrictions still apply.
- Cards use the default combination price. Select configurable products on their detail page for final variant pricing. Simple eligible items submit quantities to the Odoo shopping cart. The server applies its own validation. Pack text does not convert quantities.
- The global shop styling affects all websites sharing the database. The new pages use their own header and footer. Check the privacy URL (/privacy) against your website. The homepage displays physical goods with images. Featured picks remain available separately. The department art uses category name keywords as fallbacks. Upload an eCommerce category image to override it. Edit views/pages.xml for initial hero copy and views/store.xml for navigation and help. No new access groups or access CSV are needed because the module only extends existing models.
- Existing /shop, cart, orders, delivery and checkout remain responsible for transactions. No payment credentials, payment overrides or delivery rates are supplied.

## Staging checks
Run the included HttpCase on a disposable database with website_sale installed.

    ./odoo-bin -d TEST_DB -i lb_fresh_market --test-enable --test-tags /lb_fresh_market --stop-after-init

Check guest and signed-in prices, taxes, stock limits, configurable products, search, category links, cart quantities, checkout, pickup or delivery charges, payment in test mode and the resulting order. Test mobile widths and any custom product restrictions. Confirm the website is intended for public shopping before publishing. The controller URLs are public on all websites of the database. Do not enable on a private catalog without reviewing access requirements.

To roll back, restore previous menu and homepage settings, then restore the matching database, filestore and code backup together.

## V4 merchandising
The /market page shows up to 18 root categories in a scrollable row. Set category sequence to control their order. The homepage selects up to 10 products from the first 80 eligible products. Featured items come first, then different category and name combinations. Similar names can still appear when there are few eligible alternatives. Use the Fresh Basket product tab to choose the exact first ten by featuring ten eligible products. The product names and category labels are read from the database. Rename any test labels there. The tea promotion uses English searches. Update views/pages.xml if your catalogue uses different terms. The shopping cart, checkout and shop routes retain Odoo's own page structure.

## V5 inline cart
Upgrade with -u lb_fresh_market on a staging copy, restart all workers, and hard-refresh the page. The XML and frontend bundle must both be updated. Visit /market or /fresh/picks. Simple items use the standard same-origin /shop/cart/update_json endpoint. Items with options still open their detail pages. Add inserts one unit. The two counter buttons update the order directly. Confirm that 1, 2, 1 and 0 match after refreshing and opening /shop/cart in the same session. Check both guest and logged-in carts and limited stock. If a connection fails, inspect the actual basket before retrying. Custom cart routes or login policies may change responses.

Run node tools/cartcheck.js from the module root for the simulated client checks. The standalone preview only simulates a cart. The new footer applies to the module's own pages. Verify /privacy on your website.
