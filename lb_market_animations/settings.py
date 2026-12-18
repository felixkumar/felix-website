from odoo import fields, models

OPTIONS = ('all', 'slides', 'autoplay', 'search', 'cart', 'heart', 'hover', 'steam')


class Settings(models.TransientModel):
    _inherit = 'res.config.settings'

    lb_stop_all = fields.Boolean(config_parameter='lb_motion.all')
    lb_stop_slides = fields.Boolean(config_parameter='lb_motion.slides')
    lb_stop_autoplay = fields.Boolean(config_parameter='lb_motion.autoplay')
    lb_stop_search = fields.Boolean(config_parameter='lb_motion.search')
    lb_stop_cart = fields.Boolean(config_parameter='lb_motion.cart')
    lb_stop_heart = fields.Boolean(config_parameter='lb_motion.heart')
    lb_stop_hover = fields.Boolean(config_parameter='lb_motion.hover')
    lb_stop_steam = fields.Boolean(config_parameter='lb_motion.steam')


class Website(models.Model):
    _inherit = 'website'

    def _lb_motion_disabled(self):
        params = self.env['ir.config_parameter'].sudo()
        return ' '.join(key for key in OPTIONS if str(
            params.get_param('lb_motion.' + key, '0')
        ).lower() in ('true', '1', 'yes'))
