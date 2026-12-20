# LB Offers and Flash Sales · Odoo 18
Install alongside lb_fresh_market. The module creates no sample products, prices or live discounts during installation. Back up the database and test on staging. Extract the folder into custom_addons, restart Odoo, update Apps List and install LB Fresh Basket - Offers and Flash Sales. Alternatively, stop the local server, run the following from the Odoo directory with the correct environment and restart.

    ./odoo-bin -c odoo.conf -d do_ob -i lb_flash_sale --stop-after-init

## First offer
1. Enable pricelists and use a dedicated website pricelist with the Website field set to your LB website. Check which list is selected for your guest and signed-in shoppers. This module does not switch customer pricelists. Check your user timezone and currency.
2. As a Sales Administrator with pricelist write access open LB Offers → Offers and Flash Sales → New. Enter a public title, Special offer or Flash sale, website, pricelist, percentage, dates and products. Both kinds use timed percentage rules. Save a draft and review prices.
3. Click Schedule offer. The dates determine eligibility in Odoo. A past start takes effect immediately for new price calculations. Reload to update the phase in the backend. Stop offer removes linked rules. Duplicate to change a scheduled promotion. Do not manually edit the generated rules.
4. Check /market and /market/offers as a guest. The homepage shows up to four products from the eligible campaign ending soonest. The full page shows all eligible campaigns. Only published products appear. The card uses the default combination for one unit. View product opens Odoo's product page. Expired cards disappear on the next timer tick. Refresh to load newly started campaigns or changes made by managers.

## Pricing and operations
- A percentage applies to the product sales price across variants for quantities from one. It does not subtract from a previously discounted price. A 20% rule on a 100 base gives 80 before applicable taxes and rounding. Product rules can supersede cheaper category or global rules. Review existing rules first. Overlapping explicit product and variant rules are rejected at scheduling. Coordinate edits with other managers.
- All channels and customers using this pricelist can get the price, including for unpublished products on internal orders. Keep this list dedicated to the intended audience. No coupon stacking controls, stock reservation or per-customer quotas are added.
- The countdown is informational. Native Odoo order pricing governs cart and checkout. This module does not force repricing existing quotations, carts, or pending payments at start, stop or expiry. Test old and new carts, discounts, coupons, taxes, stock, delivery fees and payment on staging before advertising a hard cutoff. Validate guest, portal, alternate pricelists, multi-website isolation and custom checkout integrations.
- Stop active promotions before uninstalling. The uninstall hook removes remaining linked rules. Other pricelist rules are not targeted. Keep a backup.
- Simulated countdown test: node tools/timer_test.js. Odoo test on a disposable test database with a website and Sales Administrator permissions:

    ./odoo-bin -c odoo.conf -d TEST_DB -i lb_flash_sale --test-enable --test-tags /lb_flash_sale --stop-after-init

The separate standalone preview uses demonstration data and no live orders.
