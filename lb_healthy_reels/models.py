from urllib.parse import urlsplit
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class Product(models.Model):
    _inherit = 'product.template'

    lb_reel_source = fields.Selection([
        ('oats', 'Oats Meal'), ('chia', 'Chia Seed Pudding'),
        ('sandwich', 'Peanut Butter Sandwich'), ('rice', 'Brown Rice Cake'),
        ('custom', 'My HTTPS video')], string='Morning video', copy=False)
    lb_reel_url = fields.Char(string='Public MP4 URL', copy=False)
    lb_reel_order = fields.Integer(string='Reel order', default=10)
    lb_reel_live = fields.Boolean(string='Show reel on storefront', copy=False)

    @api.constrains('lb_reel_live', 'lb_reel_url', 'lb_reel_source')
    def _check_reel(self):
        for p in self:
            if p.lb_reel_live and not p.lb_reel_source:
                raise ValidationError(_('Choose a video before enabling the reel.'))
            if p.lb_reel_source == 'custom' and p.lb_reel_live:
                try:
                    url = urlsplit(p.lb_reel_url or '')
                    valid = (url.scheme == 'https' and url.hostname and not url.username
                             and not url.password and url.path.lower().endswith('.mp4'))
                except ValueError:
                    valid = False
                if not valid:
                    raise ValidationError(_('Enter a public HTTPS link to an MP4 file.'))

    def _lb_clip_src(self):
        self.ensure_one()
        if self.lb_reel_source == 'custom':
            return self.lb_reel_url
        return '/lb_healthy_reels/static/clips/%s.mp4' % self.lb_reel_source


class Website(models.Model):
    _inherit = 'website'

    def _lb_morning_reels(self):
        self.ensure_one()
        products = self.env['product.template']
        if self.env.user._is_public():
            if getattr(self, 'ecommerce_access', '') in ('logged_in', 'logged_in_users'):
                return products
            check = getattr(self, 'has_ecommerce_access', None)
            if callable(check) and not check():
                return products
        return products.search(self.sale_product_domain() + [
            ('is_published', '=', True), ('lb_reel_live', '=', True),
            ('lb_reel_source', '!=', False)
        ], order='lb_reel_order, id', limit=12)
