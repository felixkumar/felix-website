
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    lb_whatsapp_access_token = fields.Char(
        string="WhatsApp Access Token",
        config_parameter="lb_password_reset_otp.whatsapp_access_token",
        groups="base.group_system",
    )

    lb_whatsapp_phone_number_id = fields.Char(
        string="WhatsApp Phone Number ID",
        config_parameter="lb_password_reset_otp.whatsapp_phone_number_id",
        groups="base.group_system",
    )

    lb_whatsapp_api_version = fields.Char(
        string="Graph API Version",
        config_parameter="lb_password_reset_otp.whatsapp_api_version",
        groups="base.group_system",
    )

    lb_whatsapp_template_name = fields.Char(
        string="OTP Template Name",
        config_parameter="lb_password_reset_otp.whatsapp_template_name",
        groups="base.group_system",
    )

    lb_whatsapp_language_code = fields.Char(
        string="Template Language Code",
        config_parameter="lb_password_reset_otp.whatsapp_language_code",
        default="en",
        groups="base.group_system",
    )
