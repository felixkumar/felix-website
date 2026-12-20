import base64
import io
import re

import qrcode
from odoo import api, fields, models, http, _
from odoo.exceptions import ValidationError
from odoo.http import request


class Promotion(models.Model):
    _name = 'lb.app.promotion'
    _description = 'LB Google Play promotion'
    _rec_name = 'package'

    package = fields.Char(required=True, default='com.lbfreshapp', string='Android package ID')
    website_id = fields.Many2one('website', string='Website (blank for all)', ondelete='restrict')
    strip = fields.Boolean('Announcement above header', default=True)
    banner = fields.Boolean('Full-width banner', default=True)
    sticky = fields.Boolean('Android bottom bar', default=True)
    popup = fields.Boolean('Delayed popup', default=True)
    days = fields.Integer('Days between popups', default=7, required=True)
    delay = fields.Integer('Popup delay in seconds', default=12, required=True)
    qr = fields.Binary(compute='_compute_qr', store=True, attachment=False)
    strip_hits = fields.Integer(readonly=True)
    banner_hits = fields.Integer(readonly=True)
    sticky_hits = fields.Integer(readonly=True)
    popup_hits = fields.Integer(readonly=True)

    @api.constrains('package', 'days', 'delay')
    def _validate_settings(self):
        for row in self:
            if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+', row.package or '') or len(row.package)>150:
                raise ValidationError(_('Use the Android package ID, for example com.lbfreshapp.'))
            if not (1 <= row.days <= 365 and 3 <= row.delay <= 600):
                raise ValidationError(_('Choose 1 to 365 days and a delay of 3 to 600 seconds.'))

    def _play(self):
        return 'https://play.google.com/store/apps/details?id=' + self.package

    @api.depends('package')
    def _compute_qr(self):
        for row in self:
            row.qr = False
            if row.package:
                stream = io.BytesIO()
                qrcode.make(row._play()).save(stream, format='PNG')
                row.qr = base64.b64encode(stream.getvalue())


class Website(models.Model):
    _inherit = 'website'

    def _lb_app_campaign(self):
        config = self.env.ref('lb_app_promotion.config', raise_if_not_found=False)
        if config:
            config = config.sudo().exists()
            if config and (not config.website_id or config.website_id.id == self.id):
                return config
        return False


class AppStore(http.Controller):
    @http.route('/lb/app/go/<string:spot>', type='http', auth='public',
                website=True, sitemap=False, methods=['GET'])
    def go(self, spot, **kw):
        config = request.website._lb_app_campaign()
        if not config or spot not in ('strip', 'sticky', 'banner', 'popup') or not config[spot]:
            return request.redirect('/market')
        if request.httprequest.method == 'GET':
            from odoo.tools import SQL
            field = spot + '_hits'
            config.flush_recordset([field])
            request.env.cr.execute(SQL(
                'UPDATE lb_app_promotion SET %s = COALESCE(%s, 0) + 1 WHERE id = %s',
                SQL.identifier(field), SQL.identifier(field), config.id))
            config.invalidate_recordset([field])
        response = request.redirect(config._play(), code=302, local=False)
        response.headers['Cache-Control'] = 'no-store'
        return response
