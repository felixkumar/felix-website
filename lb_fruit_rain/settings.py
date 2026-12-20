from odoo import fields, models


class Settings(models.TransientModel):
    _inherit = 'res.config.settings'

    lb_rain_mix = fields.Selection([
        ('mixed', 'Fruits and vegetables'), ('fruit', 'Fruits only'),
        ('veg', 'Vegetables only'), ('off', 'Disabled')
    ], default='mixed', required=True, config_parameter='lb_fruit_rain.mix')
    lb_rain_frequency = fields.Selection([
        ('always', 'Every visit and refresh'), ('session', 'Once per tab session')
    ], default='always', required=True, config_parameter='lb_fruit_rain.frequency')
    lb_rain_duration = fields.Selection([
        ('1800', '1.8 seconds'), ('2500', '2.5 seconds'), ('3500', '3.5 seconds')
    ], default='2500', required=True, config_parameter='lb_fruit_rain.duration')
    lb_rain_count = fields.Selection([
        ('6', '6'), ('10', '10'), ('14', '14')
    ], default='10', required=True, config_parameter='lb_fruit_rain.count')
    lb_rain_mobile = fields.Selection([
        ('0', 'Off'), ('4', '4'), ('6', '6'), ('8', '8')
    ], default='6', required=True, config_parameter='lb_fruit_rain.mobile')


class Website(models.Model):
    _inherit = 'website'

    def _lb_rain_config(self):
        params = self.env['ir.config_parameter'].sudo()
        if str(params.get_param('lb_motion.all', '')).lower() in ('1', 'true', 'yes'):
            return {}
        defaults = dict(mix='mixed', frequency='always', duration='2500', count='10', mobile='6')
        config = {k: params.get_param('lb_fruit_rain.' + k, v) for k, v in defaults.items()}
        return {} if config['mix'] == 'off' else config
