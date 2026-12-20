# LB App Orders Only | Odoo 18
Requires lb_fresh_market. No live deployment is included. Off by default so installation cannot unexpectedly stop app purchases. Configuration applies per website.

## Installation
Extract lb_app_orders_only under custom_addons, restart Odoo, update Apps List and install LB App Orders Only. For your development environment stop the local server then run ./odoo-bin -c odoo.conf -d do_ob -i lb_app_orders_only --stop-after-init and restart.

## Identify the app path first
Use staging with test credentials and payment providers. Open Settings > LB App Orders, select the relevant website, set Diagnostic only and save. Website orders are still allowed. Monitor the Odoo log for "LB channel check". With unrelated browser tabs closed, add an item and proceed through the Android app checkout. The diagnostic records route group and site only, without address, payment data, identity or tokens. Example for a Linux service named odoo
    sudo journalctl -u odoo -f | grep 'LB channel check'
A separate-api entry alone does not prove that every app step is separate. Missing log entries do not prove compatibility. Check cart, checkout, address and payment. If the app calls blocked routes it needs a dedicated authenticated mobile flow before enabling in production. Browser headers, app query parameters or user agents are not trusted as exemptions.

## Enable
On staging set Order channel to App only, save and refresh. Check anonymous and logged-in web visitors. /market and /shop should allow browsing. /shop/cart and /shop/checkout redirect to /market/order-app. The JSON cart update must be rejected with no cart mutation. Test product, wishlist, photo shopping, smart cart, portal links, order history and completed payments. Complete an Android test purchase and verify exactly one confirmed order and correct payment. Test POS and backend. Before switching production reconcile pending website payments, especially orders awaiting /shop/payment/validate. Switch production to App only only after staging passes. Clear cached pages. Switch back to Normal website ordering to roll back.

## Coverage and limits
The request dispatcher enforces the route groups listed in policy.py on the configured website. Boundaries include standard shop cart, checkout, payment, smart cart state and portal acceptance/payment for draft website quotations. Standard Odoo payment provider callbacks, staff sales, POS and custom mobile APIs are not targeted. Existing carts and orders are not erased. The website is a catalogue with an Android Google Play link and QR for com.lbfreshapp. It does not transfer a cart to the app.
Custom ordering paths, alternate payment links and directly callable app APIs require separate review. This is a storefront restriction, not verification of Android app identity. An app sharing the standard storefront cannot be distinguished by this module. For verified app-only API access, the mobile backend must independently authenticate and verify the app. Do not enable on a shared-checkout deployment until that integration is ready.
