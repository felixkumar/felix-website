# LB Shopping Feedback
Odoo 18. Extract to custom_addons alongside lb_fresh_market V5, restart, update Apps List and install LB Shopping Feedback. Refresh /market. No data migration. The previous animation module is optional. Uninstall this module to remove the new effects.

Uses the existing basket control's aria-busy and confirmed data-qty updates. No API calls or changes to pricing, orders or stock. Original errors remain inline. The confirmation closes after 4.2 seconds, pauses for hover and keyboard focus, and links to /shop/cart. System reduced motion disables animation while retaining the receipt. The produce transition uses the optional lb_fresh_produce filter controls.

Check guest and signed-in baskets in staging. Try adding, changing and removing a product. Verify failed changes do not show success, try Escape, and check the Android promo bar. The HTML demo uses mock products and local quantities.
