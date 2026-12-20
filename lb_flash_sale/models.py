from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


class FlashSale(models.Model):
    _name = 'lb.flash.sale'
    _description = 'LB supermarket promotion'
    _order = 'date_start desc, id desc'

    name = fields.Char(required=True, size=70)
    kind = fields.Selection([('offer', 'Special offer'), ('flash', 'Flash sale')],
                            required=True, default='flash')
    website_id = fields.Many2one('website', required=True, ondelete='restrict')
    company_id = fields.Many2one(related='website_id.company_id', store=True)
    pricelist_id = fields.Many2one('product.pricelist', required=True, ondelete='restrict')
    product_ids = fields.Many2many('product.template', string='Products', copy=True)
    discount = fields.Float(string='Discount (%)', required=True, digits=(5, 2), default=10)
    date_start = fields.Datetime(required=True, string='Starts')
    date_end = fields.Datetime(required=True, string='Ends')
    state = fields.Selection([('draft', 'Draft'), ('scheduled', 'Scheduled'), ('stopped', 'Stopped')],
                             readonly=True, required=True, default='draft', copy=False)
    phase = fields.Selection([('draft','Draft'), ('upcoming','Upcoming'), ('live','Live'),
                              ('expired','Expired'), ('stopped','Stopped')], compute='_phase')
    rule_ids = fields.One2many('product.pricelist.item', 'lb_campaign_id', readonly=True, copy=False)

    @api.depends('state', 'date_start', 'date_end')
    def _phase(self):
        now = fields.Datetime.now()
        for sale in self:
            sale.phase = (sale.state if sale.state != 'scheduled' else
                          'upcoming' if now < sale.date_start else
                          'expired' if now > sale.date_end else 'live')

    @api.constrains('discount', 'date_start', 'date_end', 'website_id', 'pricelist_id', 'product_ids')
    def _validate_campaign(self):
        for sale in self:
            if not 0 < sale.discount < 100 or sale.date_end <= sale.date_start:
                raise ValidationError(_('Use a discount above 0 and below 100, and end after the start.'))
            if not sale.product_ids:
                raise ValidationError(_('Select at least one product.'))
            pl = sale.pricelist_id
            if pl.website_id != sale.website_id:
                raise ValidationError(_('Select a pricelist assigned to this website. Shared pricelists are excluded.'))
            if pl.company_id and pl.company_id != sale.website_id.company_id:
                raise ValidationError(_('The website and pricelist must belong to the same company.'))
            for p in sale.product_ids:
                if (not p.sale_ok or not p.active or (p.website_id and p.website_id != sale.website_id)
                        or (p.company_id and p.company_id != sale.website_id.company_id)):
                    raise ValidationError(_('Check the website, company and sale status of %s.', p.display_name))

    @api.model_create_multi
    def create(self, vals_list):
        return super().create([dict(vals, state='draft') for vals in vals_list])

    def write(self, vals):
        if 'state' in vals or 'rule_ids' in vals or any(s.state != 'draft' for s in self):
            raise UserError(_('Duplicate the campaign to change it. Stop the original if needed.'))
        return super().write(vals)

    @api.ondelete(at_uninstall=False)
    def _only_delete_drafts(self):
        if any(s.state != 'draft' for s in self):
            raise UserError(_('Only drafts can be deleted.'))

    def _lock(self):
        self.ensure_one()
        if not self.env.user.has_group('sales_team.group_sale_manager'):
            raise AccessError(_('Sales manager access required.'))
        self.check_access('write')
        self.env.cr.execute('SELECT id FROM lb_flash_sale WHERE id = %s FOR UPDATE', (self.id,))
        self.invalidate_recordset()

    def action_schedule(self):
        self._lock()
        if self.state != 'draft' or self.date_end <= fields.Datetime.now():
            raise UserError(_('Use an unexpired draft.'))
        self._validate_campaign()
        if not self.pricelist_id.active:
            raise UserError(_('The pricelist is archived.'))
        rules = self.env['product.pricelist.item']
        conflict = rules.search([
            ('pricelist_id', '=', self.pricelist_id.id),
            ('applied_on', 'in', ['1_product', '0_product_variant']),
            '|', ('product_tmpl_id', 'in', self.product_ids.ids),
                 ('product_id.product_tmpl_id', 'in', self.product_ids.ids),
            '|', ('date_start', '=', False), ('date_start', '<=', self.date_end),
            '|', ('date_end', '=', False), ('date_end', '>=', self.date_start),
        ], limit=1)
        if conflict:
            raise UserError(_('An overlapping product or variant price rule exists: %s', conflict.display_name))
        rules.create([{
            'pricelist_id': self.pricelist_id.id, 'applied_on': '1_product',
            'product_tmpl_id': product.id, 'min_quantity': 1,
            'compute_price': 'percentage', 'base': 'list_price',
            'percent_price': self.discount, 'date_start': self.date_start,
            'date_end': self.date_end, 'lb_campaign_id': self.id,
        } for product in self.product_ids])
        return super().write({'state': 'scheduled'})

    def action_stop(self):
        self._lock()
        if self.state != 'scheduled':
            raise UserError(_('Only scheduled promotions can be stopped.'))
        self.rule_ids.unlink()
        return super().write({'state': 'stopped'})


class PricelistItem(models.Model):
    _inherit = 'product.pricelist.item'

    lb_campaign_id = fields.Many2one('lb.flash.sale', index=True, copy=False, ondelete='cascade')


class Website(models.Model):
    _inherit = 'website'

    def _lb_offers(self, full=False):
        self.ensure_one()
        if self.env.user._is_public():
            if getattr(self, 'ecommerce_access', 'everyone') in ('logged_in', 'logged_in_users'):
                return []
            for name in ('has_ecommerce_access', '_has_ecommerce_access'):
                check = getattr(self, name, None)
                if callable(check) and not check():
                    return []
        now = fields.Datetime.now()
        pl = self.pricelist_id
        # Only campaign metadata is elevated. Product reads retain website access rules.
        sales = self.env['lb.flash.sale'].sudo().search([
            ('website_id', '=', self.id), ('pricelist_id', '=', pl.id),
            ('state', '=', 'scheduled'), ('date_start', '<=', now), ('date_end', '>=', now),
        ], order='date_end, id')
        blocks = []
        for sale in sales:
            products = self.env['product.template'].search(self.sale_product_domain() + [
                ('is_published', '=', True), ('id', 'in', sale.product_ids.ids)
            ], order='website_sequence, id')
            rule_ids = set(sale.rule_ids.ids)
            cards = []
            for product in products:
                info = product._get_combination_info()
                if not info.get('product_id') or not info.get('is_combination_possible') or info.get('prevent_zero_price_sale'):
                    continue
                variant = self.env['product.product'].browse(info['product_id'])
                _, rule_id = pl._get_product_price_rule(variant, 1.0, date=now)
                if rule_id not in rule_ids:
                    continue
                cards.append({'product': product, 'price': info['price'],
                              'original': info.get('list_price') if info.get('has_discounted_price') else False})
                if not full and len(cards) == 4:
                    break
            if cards:
                blocks.append({'title': sale.name, 'flash': sale.kind == 'flash',
                               'discount': '%g' % sale.discount, 'cards': cards,
                               'seconds': max(0, int((sale.date_end - now).total_seconds()))})
                if not full:
                    break
        return blocks
