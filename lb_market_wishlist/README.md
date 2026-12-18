# LB Fresh Basket wishlist for Odoo 18
Install alongside lb_fresh_market V5. Healthy Morning is optional. The breakfast extension targets the market homepage after other normal-priority extensions, including when meals are inline in pages.xml. Keep the installed meal module for its category and styling. Compatible with the supplied lb_market_alignment and lb_app_promo. Keep those folders unchanged. Requires the native website_sale_wishlist add-on on your addons path.

1. Back up and start on staging. Extract the folder lb_market_wishlist directly into custom_addons.
2. Restart Odoo, update Apps List in developer mode and install LB Fresh Basket - Wishlist. Odoo resolves dependencies. Check the Wishlist setting in Website settings for your intended storefront.
3. Hard-refresh /market. Test hearts on a simple product, breakfast item and /fresh/picks. Confirm the header count and /shop/wishlist agree after refresh. Click again to remove. The basket must remain unchanged. Configurable items open the product page to choose options.
4. Check a separate guest session and a portal login. Guest saves depend on the native Odoo session. Use the account for signed-in shopping. The module does not implement a separate customer database.
5. Test a narrow phone, /shop and your mobile app separately. This is a website extension and does not change a separate native mobile UI.

The read-only state endpoint uses product.wishlist.current() scoped to this website. Add and remove calls use standard website_sale_wishlist routes. If your build overrides these, inspect the network response for /lb/wishlist/state and the two wishlist routes. Run the included guest integration test on a disposable database with your normal configuration.

    ./odoo-bin -c odoo.conf -d TEST_DB -i lb_market_wishlist --test-enable --test-tags /lb_market_wishlist --stop-after-init

Uninstall only lb_market_wishlist to remove this storefront integration and leave native wishlist data in place.
