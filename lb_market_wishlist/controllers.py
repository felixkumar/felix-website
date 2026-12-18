from odoo import http
from odoo.http import request


class MarketWishlist(http.Controller):
    @http.route('/lb/wishlist/state', type='json', auth='public', website=True, methods=['POST'])
    def state(self):
        # Use Odoo's own guest-session / signed-in wishlist selection.
        wishes = request.env['product.wishlist'].current()
        return {str(w.product_id.id): w.id for w in wishes
                if w.website_id == request.website and w.product_id}
