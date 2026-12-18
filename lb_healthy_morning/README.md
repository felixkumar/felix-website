# Healthy Morning for LB Fresh Basket V5
Extract into custom_addons beside lb_fresh_market. Restart Odoo and update Apps List. Install LB Fresh Basket - Healthy Morning on staging first. Keep the existing theme and optional app promotion installed.

The add-on creates the Healthy Morning eCommerce category and four unpublished product templates. For an existing menu, use your existing products instead by adding Healthy Morning to their eCommerce categories. Archive unused starter templates. If you want to avoid creating the starters entirely, remove "data/meals.xml" from __manifest__.py before first installation.

Check prices in your company currency (INR assumed), company, website, taxes, delivery eligibility, serving sizes, ingredient and allergen information, and replace illustrative photos with your own as needed. Edit the short caption in the Fresh Basket product tab. Publish the desired items on your website. The category is initially shared across websites. Set its website if necessary.

Open /market in a guest window. The new section appears under the category rail only when eligible products are published. It shows up to four items by website sequence, using the Odoo combination price. Order Now opens the product detail page for purchase using normal Odoo checkout. View full menu shows the category. Test all links and prices as a customer. No time restriction is configured. The category may also be included in the ordinary product shelf.
