import base64
from odoo import http, _, fields
from odoo.http import request
from odoo.exceptions import AccessError, ValidationError


from odoo import http
from odoo.http import request

import hmac
import hashlib
import logging
from odoo import http, fields

_logger = logging.getLogger(__name__)


import hashlib
import hmac
import logging
from odoo import http, fields
from odoo.http import request
import json
from odoo import http
from odoo.http import request
from markupsafe import escape

_logger = logging.getLogger(__name__)

class SaleOrderAPIController(http.Controller):

    @http.route('/app-privacy-policy', type='http', auth='public', website=True, sitemap=True)
    def app_privacy_policy(self, **kwargs):
        return request.render('lb_product_reviews.lb_fresh_privacy_policy_template')

    @http.route('/delete-account', type='http', auth='public', website=True, sitemap=True)
    def delete_account_page(self, **kwargs):
        return request.render('lb_product_reviews.lb_fresh_delete_account_template', {
            'submitted': False,
        })

    @http.route('/delete-account/submit', type='http', auth='public', methods=['POST'], website=True, csrf=True)
    def delete_account_submit(self, **post):
        full_name = (post.get('full_name') or '').strip()
        phone = (post.get('phone') or '').strip()
        email = (post.get('email') or '').strip()
        reason = (post.get('reason') or '').strip()

        body_html = f"""
                <p><strong>New Account Deletion Request – LB Fresh</strong></p>
                <ul>
                    <li><strong>Name:</strong> {escape(full_name)}</li>
                    <li><strong>Registered Phone:</strong> {escape(phone)}</li>
                    <li><strong>Registered Email:</strong> {escape(email or 'Not provided')}</li>
                    <li><strong>Reason:</strong> {escape(reason or 'Not provided')}</li>
                </ul>
                <p>Please verify the customer account in Odoo and complete deletion within 30 days.</p>
            """
        mail_values = {
            'subject': f'Account Deletion Request – LB Fresh ({phone})',
            'email_to': 'lbfreshbasket@gmail.com',
            'body_html': body_html,
        }
        request.env['mail.mail'].sudo().create(mail_values).send()

        return request.render('lb_product_reviews.lb_fresh_delete_account_template', {
            'submitted': True,
            'submitted_contact': phone or email,
        })

    @http.route('/api/delivery/address/select_and_verify', type='json', auth='public', methods=['POST'], csrf=False)
    def select_and_verify_address(self, order_id=None, address_id=None, **kw):
        """
        Assigns the selected address_id to order.partner_shipping_id and verifies it.
        """
        if not order_id or not address_id:
            return {
                'status': 'error',
                'message': 'Both "order_id" and "address_id" are required.'
            }

        try:
            order = request.env['sale.order'].sudo().browse(int(order_id))
            address = request.env['res.partner'].sudo().browse(int(address_id))

            if not order.exists():
                return {'status': 'error', 'message': f'Sale Order {order_id} not found.'}
            if not address.exists():
                return {'status': 'error', 'message': f'Address ID {address_id} not found.'}

            # Update the sale order's delivery address
            order.sudo().write({'partner_shipping_id': address.id})

            # Verify the updated address
            missing_fields = []
            if not address.street:
                missing_fields.append('street')
            if not address.city:
                missing_fields.append('city')
            if not address.zip:
                missing_fields.append('zip')

            contact_phone = address.phone or address.mobile or order.partner_id.phone or order.partner_id.mobile
            if not contact_phone:
                missing_fields.append('phone')

            if missing_fields:
                return {
                    'status': 'invalid',
                    'is_valid': False,
                    'message': f'Address updated on order, but missing required fields: {", ".join(missing_fields)}.',
                    'order_id': order.id,
                    'order_name': order.name,
                    'selected_address_id': address.id,
                    'missing_fields': missing_fields
                }

            return {
                'status': 'success',
                'is_valid': True,
                'message': f'Delivery address successfully set to "{address.name}" and verified.',
                'order_id': order.id,
                'order_name': order.name,
                'selected_address': {
                    'address_id': address.id,
                    'name': address.name,
                    'street': address.street,
                    'street2': address.street2 or '',
                    'city': address.city,
                    'state': address.state_id.name if address.state_id else '',
                    'zip': address.zip,
                    'phone': contact_phone
                }
            }

        except Exception as e:
            _logger.error(f"Error selecting address for order {order_id}: {str(e)}", exc_info=True)
            return {'status': 'error', 'message': str(e)}

    @http.route('/api/delivery/address/list', type='json', auth='public', methods=['POST'], csrf=False)
    def get_customer_delivery_addresses(self, order_id=None, **kw):
        """
        Returns the list of all delivery addresses (type='delivery' or 'other' or parent)
        associated with the customer on the given Sale Order.
        """
        if not order_id and 'order_id' in kw:
            order_id = kw.get('order_id')

        if not order_id:
            return {'status': 'error', 'message': 'Parameter "order_id" is required.'}

        try:
            order = request.env['sale.order'].sudo().browse(int(order_id))
            if not order.exists():
                return {'status': 'error', 'message': f'Sale order ID {order_id} not found.'}

            customer = order.partner_id
            
            # Search for child contacts of type 'delivery' or the parent contact itself
            addresses = request.env['res.partner'].sudo().search([
                '|',
                ('id', '=', customer.id),
                ('parent_id', '=', customer.id),
                ('type', 'in', ['delivery', 'other', 'contact'])
            ])

            address_list = []
            for addr in addresses:
                # Check for completeness of each address
                missing = []
                if not addr.street: missing.append('street')
                if not addr.city: missing.append('city')
                if not addr.zip: missing.append('zip')
                
                phone = addr.phone or addr.mobile or customer.phone or customer.mobile
                if not phone: missing.append('phone')

                address_list.append({
                    'address_id': addr.id,
                    'name': addr.name,
                    'type': addr.type,
                    'is_current_selected': (addr.id == order.partner_shipping_id.id),
                    'street': addr.street or '',
                    'street2': addr.street2 or '',
                    'city': addr.city or '',
                    'state_id': addr.state_id.id if addr.state_id else False,
                    'state_name': addr.state_id.name if addr.state_id else '',
                    'zip': addr.zip or '',
                    'phone': phone or '',
                    'is_complete': len(missing) == 0,
                    'missing_fields': missing
                })

            return {
                'status': 'success',
                'order_id': order.id,
                'order_name': order.name,
                'customer_id': customer.id,
                'customer_name': customer.name,
                'selected_shipping_id': order.partner_shipping_id.id,
                'delivery_addresses': address_list
            }

        except Exception as e:
            _logger.error(f"Error fetching addresses for order {order_id}: {str(e)}", exc_info=True)
            return {'status': 'error', 'message': str(e)}

    # Change auth='user' to auth='public' or auth='none'
    @http.route('/api/delivery/order/validate_minimum', type='json', auth='public', methods=['POST'], csrf=False)
    def validate_order_minimum(self, order_id=None, **kw):
        """Validate if order total meets 149 minimum value excluding delivery charges."""
        MINIMUM_ORDER_VALUE = 149.0

        if not order_id:
            return {
                'status': 'error',
                'message': 'Parameter "order_id" is required.'
            }

        try:
            # Use sudo() to allow public access to read the sale order
            order = request.env['sale.order'].sudo().browse(int(order_id))

            if not order.exists():
                return {
                    'status': 'error',
                    'message': f'Sale order ID {order_id} not found.'
                }

            qualifying_total = 0.0

            for line in order.order_line:
                if getattr(line, 'is_delivery', False):
                    continue

                product_name = line.product_id.name or ''
                if 'delivery charge' in product_name.lower() or 'shipping' in product_name.lower():
                    continue

                qualifying_total += line.price_total

            qualifying_total = round(qualifying_total, 2)

            if qualifying_total < MINIMUM_ORDER_VALUE:
                shortfall = round(MINIMUM_ORDER_VALUE - qualifying_total, 2)
                return {
                    'status': 'error',
                    'error_code': 'MINIMUM_ORDER_VALUE_NOT_MET',
                    'message': f'Minimum order value is 149 (excluding delivery charges). Please add items worth {shortfall} more.',
                    'qualifying_total': qualifying_total,
                    'minimum_required': MINIMUM_ORDER_VALUE,
                    'shortfall': shortfall
                }

            return {
                'status': 'success',
                'message': 'Order meets minimum value requirement.',
                'order_id': order.id,
                'qualifying_total': qualifying_total,
                'amount_total': order.amount_total
            }

        except Exception as e:
            _logger.error(f"Validation error for order {order_id}: {str(e)}", exc_info=True)
            return {
                'status': 'error',
                'message': f'Validation error: {str(e)}'
            }


    @http.route(
        "/api/v1/sale/razorpay_config",
        type="json",
        auth="public",
        methods=["POST"],
        csrf=False,
    )
    def get_razorpay_config(self, company_id=None, **kwargs):
        domain = [("code", "=", "razorpay"), ("state", "in", ["test", "enabled"])]
        if company_id:
            domain.append(("company_id", "=", int(company_id)))

        provider = request.env["payment.provider"].sudo().search(domain, limit=1)
        if not provider:
            return {"status": "error", "message": "Active Razorpay provider not found"}

        return {
            "status": "success",
            "data": {
                "provider_id": provider.id,
                "state": provider.state,
                "key_id": provider.razorpay_key_id,
                "razorpay_key_secret": provider.razorpay_key_secret
            },
        }

    CANCELED_OR_FAILED_STATUSES = {
        'failed',
        'failure',
        'cancel',
        'cancelled',
        'user_cancelled',
        'dismissed',
        'aborted',
    }
    
    @http.route(
        '/api/v1/sale/process_razorpay_payments',
        type='json',
        auth='public',
        methods=['POST'],
        csrf=False,
    )
    def process_razorpay_payment(
            self,
            order_id,
            journal_id,
            razorpay_payment_id=None,
            razorpay_order_id=None,
            razorpay_signature=None,
            payment_status='success',
            payment_method_line_id=None,
            error_message=None,
            **kwargs
    ):
        """
        Odoo 18 Mobile API: Rejects canceled/failed payments safely, verifies
        Razorpay signature, processes payment idempotently, confirms SO,
        creates/posts Invoice, and registers Payment.
        """
        payload = request.get_json_data() if request.httprequest.data else {}

        _logger.info("========== RAZORPAY PAYMENT API ==========")
        _logger.info("Incoming Payload: %s", json.dumps(payload, indent=4, default=str))

        if isinstance(payload, dict):
            for key, value in payload.items():
                _logger.info("Received Field: %s = %s", key, value)

        _logger.info("========== END REQUEST DATA ==========")

        # 1. Fetch Sale Order
        order = request.env['sale.order'].sudo().browse(order_id)
        if not order.exists():
            return {
                'status': 'error',
                'message': f'Sale Order ID {order_id} not found.',
            }

        # 2. Idempotency Check: Prevent duplicate payment processing
        paid_invoices = order.invoice_ids.filtered(
            lambda inv: inv.state == 'posted' and inv.payment_state in ('paid', 'in_payment')
        )
        if paid_invoices:
            invoice = paid_invoices[0]
            return {
                'status': 'success',
                'already_processed': True,
                'order_id': order.id,
                'invoice_id': invoice.id,
                'invoice_number': invoice.name,
                'payment_state': invoice.payment_state,
                'message': 'This order has already been paid and processed.',
            }

        # 3. Check Payment Status & Require a Valid Razorpay Payment ID
        normalized_status = (
            payment_status.strip().lower()
            if isinstance(payment_status, str)
            else ''
        )
        clean_payment_id = (
            razorpay_payment_id.strip()
            if isinstance(razorpay_payment_id, str)
            else razorpay_payment_id
        )

        if normalized_status in self.CANCELED_OR_FAILED_STATUSES or not clean_payment_id:
            return {
                'status': 'payment_failed',
                'order_id': order.id,
                'order_state': order.state,
                'payment_state': 'not_paid',
                'razorpay_payment_id': clean_payment_id,
                'message': (
                        error_message
                        or 'Payment was canceled, failed, or missing a valid razorpay_payment_id.'
                ),
            }

        # 4. Mandatory Signature Verification (Fail Closed)
        razorpay_secret = (
            request.env['ir.config_parameter'].sudo().get_param('razorpay.secret_key')
        )
        if not razorpay_secret:
            return {
                'status': 'error',
                'message': 'Server configuration error: razorpay.secret_key is not set.',
            }

        if not razorpay_order_id or not razorpay_signature:
            return {
                'status': 'error',
                'message': (
                    'Security validation failed: Missing razorpay_order_id or razorpay_signature.'
                ),
            }

        msg = f"{razorpay_order_id}|{clean_payment_id}"
        generated_signature = hmac.new(
            razorpay_secret.encode('utf-8'),
            msg.encode('utf-8'),
            hashlib.sha256,
        ).hexdigest()

        if not hmac.compare_digest(generated_signature, razorpay_signature):
            return {
                'status': 'error',
                'message': 'Razorpay signature verification failed. Invalid request payload.',
            }

        # 5. Business Logic Flow
        try:
            # Step A: Confirm Sale Order if draft or sent
            if order.state in ('draft', 'sent'):
                order.action_confirm()

            # Step B: Generate Invoice (Reuse existing draft invoices or create new)
            invoices = order.invoice_ids.filtered(lambda i: i.state == 'draft')
            if not invoices:
                invoices = order._create_invoices()

            if not invoices:
                return {
                    'status': 'error',
                    'message': 'Failed to generate invoice for the sales order.',
                }

            # Step C: Validate / Post Invoice
            invoices.action_post()
            invoice = invoices[0]

            # Step D: Fetch Journal
            journal = request.env['account.journal'].sudo().browse(journal_id)
            if not journal.exists():
                return {
                    'status': 'error',
                    'message': f'Journal ID {journal_id} not found.',
                }

            # Step E: Resolve Inbound Payment Method Line
            if not payment_method_line_id:
                payment_method_line_id = journal.inbound_payment_method_line_ids[:1].id

            if not payment_method_line_id:
                return {
                    'status': 'error',
                    'message': (
                        f'No valid inbound payment method configured for Journal ID {journal_id}.'
                    ),
                }

            # Step F: Register Payment via Odoo 18 Wizard
            payment_memo = f"Razorpay ID: {clean_payment_id}"

            payment_wizard = (
                request.env['account.payment.register']
                .sudo()
                .with_context(active_model='account.move', active_ids=invoices.ids)
                .create({
                    'journal_id': journal_id,
                    'payment_method_line_id': payment_method_line_id,
                    'amount': invoice.amount_residual,
                    'payment_date': fields.Date.today(),
                    'communication': payment_memo,
                })
            )

            payments = payment_wizard._create_payments()

            # Invalidate cache to force updated payment status return
            invoice.invalidate_recordset(['payment_state'])

            return {
                'status': 'success',
                'order_id': order.id,
                'order_state': order.state,
                'invoice_id': invoice.id,
                'invoice_number': invoice.name,
                'invoice_state': invoice.state,
                'payment_state': invoice.payment_state,
                'razorpay_payment_id': clean_payment_id,
                'razorpay_order_id': razorpay_order_id,
                'payment_ids': payments.ids,
                'message': (
                    'Razorpay payment processed, invoice validated, and payment registered successfully.'
                ),
            }

        except Exception as e:
            _logger.exception("Razorpay processing error for Order %s: %s", order_id, str(e))
            return {
                'status': 'error',
                'message': f'Internal Processing Error: {str(e)}',
            }

class SaleCouponAPI(http.Controller):

    @http.route(
        '/api/sale_order/remove_coupon',
        type='json',
        auth='public',
        website=True,
        methods=['POST'],
        csrf=False,
    )
    def remove_coupon(self, order_id=None, product_id=5816, **kwargs):
        """Removes an applied coupon or discount line from a sale order.

        If order_id is not passed, it defaults to the active user's current draft cart.
        """
        # 1. Fetch target order by order_id, or default to the user's active cart
        if order_id:
            order = (
                request.env['sale.order']
                .sudo()
                .browse(int(order_id))
                .exists()
            )
        else:
            order = (
                request.env['sale.order']
                .sudo()
                .search([
                    ('partner_id', '=', request.env.user.partner_id.id),
                    ('state', 'in', ['draft', 'sent']),
                ], limit=1)
            )

        if not order or order.state not in ['draft', 'sent']:
            return {
                'status': 'error',
                'message': _('Valid active draft order not found.'),
            }

        # 2. Locate coupon/discount lines (matching specific product_id OR negative price)
        discount_lines = order.order_line.filtered(
            lambda l: l.product_id.id == int(product_id) or l.price_unit < 0
        )

        if not discount_lines:
            return {
                'status': 'error',
                'message': _('No active coupon found on this order.'),
            }

        # 3. Unlink coupon lines and update order totals
        try:
            discount_lines.sudo().unlink()

            # Recalculate sales order totals
            order._amount_all()

            return {
                'status': 'success',
                'message': _('Coupon removed successfully.'),
                'data': {
                    'order_id': order.id,
                    'order_name': order.name,
                    'subtotal': order.amount_untaxed,
                    'tax': order.amount_tax,
                    'total_amount': order.amount_total,
                },
            }

        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to remove coupon: {str(e)}',
            }
            
    @http.route('/api/cart/apply_coupon', type='json', auth='user', methods=['POST'], csrf=False)
    def apply_coupon(self, promo_code, **kw):
        """
        Validates and applies a coupon/promo code to the current active order.
        Expects JSON payload: {"promo_code": "DISCOUNT10"}
        """
        if not promo_code:
            return {
                'status': 'error',
                'message': 'Coupon code is required.'
            }

        # 1. Fetch the active draft order for the authenticated user
        sale_order = request.env['sale.order'].sudo().search([
            ('partner_id', '=', request.env.user.partner_id.id),
            ('state', 'in', ['draft', 'sent'])
        ], order='id desc', limit=1)

        if not sale_order:
            return {
                'status': 'error',
                'message': 'No active shopping cart/order found.'
            }

        # 2. Search for a valid loyalty card / coupon matching the code
        coupon = request.env['loyalty.card'].sudo().search([
            ('code', '=', promo_code.strip()),
            ('program_id.active', '=', True)
        ], limit=1)

        if not coupon:
            return {
                'status': 'error',
                'message': 'Invalid coupon code.'
            }

        # 3. Validate coupon criteria (expiration, usage limits)
        if coupon.expiration_date and coupon.expiration_date < request.env.cr.now().date():
            return {
                'status': 'error',
                'message': 'This coupon has expired.'
            }

        # 4. Apply coupon reward to the sales order
        try:
            # Odoo 16+ Loyalty Program application hook
            status = sale_order._try_apply_code(promo_code.strip())
            
            if status.get('error'):
                return {
                    'status': 'error',
                    'message': status['error']
                }

            # Recalculate totals after applying discount
            sale_order._amount_all()

            return {
                'status': 'success',
                'message': 'Coupon applied successfully!',
                'data': {
                    'order_id': sale_order.id,
                    'order_name': sale_order.name,
                    'subtotal': sale_order.amount_untaxed,
                    'tax': sale_order.amount_tax,
                    'total': sale_order.amount_total,
                }
            }

        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to apply coupon: {str(e)}'
            }


class MobileAuthController(http.Controller):

    @http.route(
        '/web/session/authenticate',
        type='json',
        auth='none',
        csrf=False,
        cors='*',
    )
    def authenticate(self, db, login, password, base_location=None):
        """Authenticates a user session and returns mobile session metadata."""
        # Odoo 17/18 expects a credential dictionary as the 2nd argument
        credential = {'type': 'password', 'login': login, 'password': password}
        request.session.authenticate(db, credential)

        session_info = request.env['ir.http'].session_info()
        user = request.env.user

        session_info.update({
            'uid': user.id,
            'partner_id': user.partner_id.id if user.partner_id else False,
            'username': user.name,
            'user_email': user.login or user.email,
            'session_id': request.session.sid,
        })

        return session_info


class ProductAPI(http.Controller):

    @http.route(
        ["/api/products/top_selling", "/api/products/top_selling/"],
        type="json",
        auth="public",
        methods=["GET", "POST", "OPTIONS"],
        csrf=False,
        cors="*",
    )
    def get_top_selling_products(self, limit=10, **kwargs):
        """Fetches top selling storable and consumable products."""
        try:
            limit = int(limit)
        except (ValueError, TypeError):
            limit = 10

        top_sales = (
            request.env["sale.report"]
            .sudo()
            .read_group(
                domain=[
                    ("state", "in", ["sale", "done"]),
                    ("product_tmpl_id.type", "in", ["consu", "product"]),
                ],
                fields=["product_tmpl_id", "product_uom_qty:sum"],
                groupby=["product_tmpl_id"],
                orderby="product_uom_qty desc",
                limit=limit,
            )
        )

        top_template_ids = [
            item["product_tmpl_id"][0]
            for item in top_sales
            if item.get("product_tmpl_id")
        ]

        if not top_template_ids:
            return {"status": 200, "count": 0, "products": []}

        products = (
            request.env["product.template"].sudo().browse(top_template_ids)
        )

        products_data = products.read(
            [
                "id",
                "name",
                "display_name",
                "list_price",
                "sales_count",
                "qty_available",
                "virtual_available",
                "categ_id",
                "uom_id",
                "image_512",
            ]
        )

        return {
            "status": 200,
            "count": len(products_data),
            "products": products_data,
        }


class LBProductReviews(http.Controller):

    def _stats(self, product):
        Review = request.env['lb.product.review'].sudo()
        reviews = Review.search([
            ('product_tmpl_id', '=', product.id),
            ('state', '=', 'approved'),
            ('active', '=', True),
        ])
        counts = {str(i): 0 for i in range(1, 6)}
        for review in reviews:
            counts[review.rating] += 1
        total = len(reviews)
        average = sum(int(r.rating) for r in reviews) / total if total else 0
        return {
            'reviews': reviews,
            'counts': counts,
            'total': total,
            'average': average,
        }

    @http.route(
        '/lb_product_reviews/list', type='json', auth='public', website=True
    )
    def review_list(self, product_id, page=1, sort='recent'):
        product = (
            request.env['product.template']
            .sudo()
            .browse(int(product_id))
            .exists()
        )
        if not product:
            return {'error': _('Product not found.')}
        stats = self._stats(product)
        reviews = stats['reviews']
        if sort == 'highest':
            reviews = reviews.sorted(
                lambda r: (-int(r.rating), r.create_date), reverse=False
            )
        elif sort == 'lowest':
            reviews = reviews.sorted(
                lambda r: (int(r.rating), r.create_date), reverse=False
            )
        elif sort == 'helpful':
            reviews = reviews.sorted(
                lambda r: (-r.helpful_count, r.create_date), reverse=False
            )
        else:
            reviews = reviews.sorted(lambda r: r.create_date, reverse=True)
        page = max(1, int(page))
        per_page = 10
        offset = (page - 1) * per_page
        data = []
        for r in reviews[offset : offset + per_page]:
            data.append({
                'id': r.id,
                'title': r.name,
                'rating': int(r.rating),
                'review': r.review,
                'customer': r.partner_id.name or _('Customer'),
                'date': fields.Date.to_string(r.create_date.date())
                if r.create_date
                else '',
                'verified': r.verified_purchase,
                'helpful': r.helpful_count,
            })
        return {
            'items': data,
            'total': stats['total'],
            'average': stats['average'],
            'counts': stats['counts'],
        }

    @http.route(
        '/lb_product_reviews/submit',
        type='http',
        auth='user',
        website=True,
        methods=['POST'],
        csrf=True,
    )
    def submit(self, product_id, rating, title, review, **kwargs):
        product = (
            request.env['product.template']
            .sudo()
            .browse(int(product_id))
            .exists()
        )
        if not product:
            return request.redirect('/shop')
        vals = {
            'product_tmpl_id': product.id,
            'partner_id': request.env.user.partner_id.id,
            'rating': str(rating),
            'name': (title or '').strip()[:200] or _('Review'),
            'review': (review or '').strip(),
            'state': 'pending',
        }
        for index in range(1, 4):
            upload = kwargs.get('image_%s' % index)
            if upload and getattr(upload, 'read', None):
                vals['image_%s' % index] = base64.b64encode(upload.read())
        try:
            request.env['lb.product.review'].sudo().create(vals)
        except (ValidationError, AccessError):
            return request.redirect(
                '/shop/product/%s?lb_review_error=1#lb-product-reviews'
                % product.id
            )
        return request.redirect(
            '/shop/product/%s?lb_review_submitted=1#lb-product-reviews'
            % product.id
        )

    @http.route(
        '/lb_product_reviews/helpful/<int:review_id>',
        type='json',
        auth='public',
        website=True,
        methods=['POST'],
        csrf=False,
    )
    def helpful(self, review_id):
        review = (
            request.env['lb.product.review'].sudo().browse(review_id).exists()
        )
        if not review or review.state != 'approved' or not review.active:
            return {'error': _('Review not found.')}
        return {'helpful': review.increment_helpful()}

    @http.route(
        '/api/delivery/update_customer_location',
        type='http',
        auth='public',
        methods=['POST'],
        csrf=False
    )
    def update_customer_location(self, **kwargs):
        try:
            data = json.loads(request.httprequest.data or '{}')

            order_id = data.get('order_id')
            latitude = data.get('customer_latitude')
            longitude = data.get('customer_longitude')

            if not order_id or latitude is None or longitude is None:
                return request.make_json_response({
                    'success': False,
                    'message': 'order_id, customer_latitude and '
                               'customer_longitude are required.'
                }, status=400)

            try:
                order_id = int(order_id)
                latitude = float(latitude)
                longitude = float(longitude)
            except (ValueError, TypeError):
                return request.make_json_response({
                    'success': False,
                    'message': 'Invalid order ID or GPS coordinates.'
                }, status=400)

            if not (-90 <= latitude <= 90):
                return request.make_json_response({
                    'success': False,
                    'message': 'Invalid latitude. Must be between -90 and 90.'
                }, status=400)

            if not (-180 <= longitude <= 180):
                return request.make_json_response({
                    'success': False,
                    'message': 'Invalid longitude. Must be between -180 and 180.'
                }, status=400)

            # IMPORTANT: Replace public access with your authenticated
            # customer/session validation before using this in production.
            order = request.env['sale.order'].sudo().browse(order_id).exists()

            if not order:
                return request.make_json_response({
                    'success': False,
                    'message': 'Sale order not found.'
                }, status=404)

            order.write({
                'customer_latitude': latitude,
                'customer_longitude': longitude,
            })

            return request.make_json_response({
                'success': True,
                'message': 'Customer location updated successfully.',
                'data': {
                    'order_id': order.id,
                    'order_name': order.name,
                    'customer_latitude': order.customer_latitude,
                    'customer_longitude': order.customer_longitude,
                }
            }, status=200)

        except Exception:
            _logger.exception('Failed to update customer location')
            return request.make_json_response({
                'success': False,
                'message': 'Unable to update customer location.'
            }, status=500)

    @http.route(
        '/api/delivery/store_location',
        type='http',
        auth='public',
        methods=['POST'],
        csrf=False
    )
    def get_store_location(self, **kwargs):
        try:
            data = json.loads(request.httprequest.data or '{}')
            order_id = data.get('order_id')

            if not order_id:
                return request.make_json_response({
                    'success': False,
                    'message': 'order_id is required.'
                }, status=400)

            try:
                order_id = int(order_id)
            except (ValueError, TypeError):
                return request.make_json_response({
                    'success': False,
                    'message': 'Invalid order_id.'
                }, status=400)

            order = request.env['sale.order'].sudo().browse(order_id).exists()

            if not order:
                return request.make_json_response({
                    'success': False,
                    'message': 'Sale order not found.'
                }, status=404)

            return request.make_json_response({
                'success': True,
                'message': 'Store location fetched successfully.',
                'data': {
                    'order_id': order.id,
                    'order_name': order.name,
                    'store_latitude': order.store_latitude,
                    'store_longitude': order.store_longitude,
                }
            }, status=200)

        except Exception:
            return request.make_json_response({
                'success': False,
                'message': 'Unable to fetch store location.'
            }, status=500)