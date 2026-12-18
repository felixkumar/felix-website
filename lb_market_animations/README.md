# LB Market Animations · Odoo 18

Install alongside lb_fresh_market V5. Copy the extracted lb_market_animations folder into custom_addons. Restart Odoo, refresh the Apps List in developer mode and install LB Fresh Basket - Market Animations. Do not replace your other modules. Reload /market with a hard refresh.

Administrators can use Settings → LB Animations to disable all additions or individual features. Save and refresh the storefront. The switches affect all websites in this database using LB pages. Existing theme hover effects are independent. Uninstall this add-on to revert.

The original first slide stays in place. Additional slides use the first available breakfast image, the first crossed-out price with a product image, the existing Google Play link, and the tea banner. Missing optional content is skipped. No promotion, order or price is created. The carousel advances every 5 seconds. Hover pauses temporarily. Manual navigation and keyboard focus pause rotation until Play. Reduced motion starts paused and suppresses new effects. Search hints change every 3 seconds only while empty and unfocused.

The client observes changes to V5 data-qty and wishlist aria-pressed after confirmation. It does not submit requests, edit quantities or override payment handling. If the header is above the visible screen, the image travels toward its position at the upper edge. Wishlist feedback needs the LB wishlist module. Healthy Morning and the Play promo are optional.

Staging checks
1. Check /market on desktop and phone, including the arrows, pause, slide links and search submission. Test /fresh/picks and /fresh/departments.
2. Add a simple product and refresh /shop/cart to check the actual quantity. A rejected add and the minus button should not trigger a flight. Save a product on /market and verify /shop/wishlist.
3. Check the tea section, hover and reduced motion. Test Settings with Disable all enabled. Clear it and save again to restore animations.

The separate HTML preview uses sample data and simulated controls. It does not connect to Odoo.

Run node tools/test-motion.js from the module folder to run simulated client checks without Odoo.
