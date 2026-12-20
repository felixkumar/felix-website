# LB Smart Cart & Free Delivery Progress | Odoo 18

Requires lb_fresh_market V5. Extract lb_smart_cart into custom_addons and restart, update Apps List and install LB Smart Cart & Free Delivery Progress. With the development server stopped, an alternative is ./odoo-bin -c odoo.conf -d do_ob -i lb_smart_cart --stop-after-init followed by the normal restart.

Open Settings > LB Smart Cart. Select the website, enter the actual free delivery threshold in INR and the address or distance conditions, then save. Zero disables the estimate. By default a confirmed quantity increase in the LB shelf opens the drawer. Choose manual mode for a quieter experience. The basket link works on pages using lb_fresh_market.navigation. Without JS it remains a normal link.

The meter estimates progress from tax-inclusive goods totals less negative adjustments. It excludes standard delivery lines and positive services. It does not change the carrier, distance tiers, fees, minimum order or free delivery rules. For eligibility that varies by zone or product, leave the goal at zero unless this estimate fits your policy. Custom packing charges entered as goods may affect the estimate. Current order total comes from the draft order. Delivery shows the standard Odoo delivery line when present. Additional charges or custom lines may only be apparent at checkout.

The public read route accepts no cart identifier and reads the current website session's draft order. Standard Odoo cart updates handle edits. Whole-unit simple goods can be edited. Use Full basket for special products and other options. Suggestions link to product details. The preview uses sample data only.

Before production verify guest and portal baskets, public access restrictions, product variants, discounts, out-of-stock warnings, +/- and last-line removal. Check a near and far delivery address, the actual checkout totals and custom payment flow. No live database was used for the included browser simulation.
