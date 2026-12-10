import hashlib
import hmac
import secrets
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResUsers(models.Model):
    _inherit = "res.users"

    lb_email_otp_hash = fields.Char(
        string="Email OTP Hash",
        groups="base.group_system",
        copy=False,
    )
    lb_email_otp_expiry = fields.Datetime(
        string="Email OTP Expiry",
        groups="base.group_system",
        copy=False,
    )
    lb_email_otp_attempts = fields.Integer(
        string="Email OTP Attempts",
        groups="base.group_system",
        default=0,
        copy=False,
    )
    lb_email_otp_last_sent = fields.Datetime(
        string="Email OTP Last Sent",
        groups="base.group_system",
        copy=False,
    )

    lb_whatsapp_otp_hash = fields.Char(
        string="WhatsApp OTP Hash",
        groups="base.group_system",
        copy=False,
    )
    lb_whatsapp_otp_expiry = fields.Datetime(
        string="WhatsApp OTP Expiry",
        groups="base.group_system",
        copy=False,
    )
    lb_whatsapp_otp_attempts = fields.Integer(
        string="WhatsApp OTP Attempts",
        groups="base.group_system",
        default=0,
        copy=False,
    )
    lb_whatsapp_otp_last_sent = fields.Datetime(
        string="WhatsApp OTP Last Sent",
        groups="base.group_system",
        copy=False,
    )

    lb_reset_token_hash = fields.Char(
        string="Password Reset Token Hash",
        groups="base.group_system",
        copy=False,
    )
    lb_reset_token_expiry = fields.Datetime(
        string="Password Reset Token Expiry",
        groups="base.group_system",
        copy=False,
    )

    @api.model
    def _lb_get_secret(self):
        ICP = self.env["ir.config_parameter"].sudo()
        key = "lb_password_reset_otp.secret"

        secret = ICP.get_param(key)

        if not secret:
            secret = secrets.token_hex(32)
            ICP.set_param(key, secret)

        return secret

    @api.model
    def _lb_hash_value(self, value):
        secret = self._lb_get_secret().encode("utf-8")
        value = (value or "").encode("utf-8")

        return hmac.new(
            secret,
            value,
            hashlib.sha256,
        ).hexdigest()

    @api.model
    def _lb_generate_otp(self):
        return f"{secrets.randbelow(1000000):06d}"

    @api.model
    def _lb_generate_reset_token(self):
        return secrets.token_urlsafe(48)

    def _lb_clear_otp(self, channel):
        self.ensure_one()

        if channel == "email":
            self.sudo().write({
                "lb_email_otp_hash": False,
                "lb_email_otp_expiry": False,
                "lb_email_otp_attempts": 0,
            })

        elif channel == "whatsapp":
            self.sudo().write({
                "lb_whatsapp_otp_hash": False,
                "lb_whatsapp_otp_expiry": False,
                "lb_whatsapp_otp_attempts": 0,
            })

        else:
            raise ValidationError(_("Unsupported OTP channel."))

    def _lb_create_otp(self, channel):
        print('>>>>>>>>>.i am herrrrrr')
        self.ensure_one()

        now = fields.Datetime.now()

        if channel not in ("email", "whatsapp"):
            return False, _("Unsupported OTP channel.")

        if channel == "email":
            last_sent = self.lb_email_otp_last_sent
            prefix = "lb_email"
        else:
            last_sent = self.lb_whatsapp_otp_last_sent
            prefix = "lb_whatsapp"

        if last_sent and now < last_sent + timedelta(seconds=60):
            return False, _("Please wait before requesting another OTP.")

        otp = self._lb_generate_otp()

        self.sudo().write({
            f"{prefix}_otp_hash": self._lb_hash_value(otp),
            f"{prefix}_otp_expiry": now + timedelta(minutes=5),
            f"{prefix}_otp_attempts": 0,
            f"{prefix}_otp_last_sent": now,
            "lb_reset_token_hash": False,
            "lb_reset_token_expiry": False,
        })

        return True, otp

    def _lb_verify_otp(self, channel, otp):
        self.ensure_one()

        if channel not in ("email", "whatsapp"):
            return False, _("Unsupported OTP channel.")

        prefix = "lb_email" if channel == "email" else "lb_whatsapp"

        hash_field = f"{prefix}_otp_hash"
        expiry_field = f"{prefix}_otp_expiry"
        attempts_field = f"{prefix}_otp_attempts"

        stored_hash = self[hash_field]
        expiry = self[expiry_field]
        attempts = self[attempts_field] or 0

        now = fields.Datetime.now()

        if not stored_hash or not expiry or now > expiry:
            self._lb_clear_otp(channel)
            return False, _("Invalid or expired OTP.")

        if attempts >= 5:
            self._lb_clear_otp(channel)
            return False, _("Too many incorrect attempts. Request a new OTP.")

        supplied_hash = self._lb_hash_value(otp)

        if not hmac.compare_digest(stored_hash, supplied_hash):
            self.sudo().write({
                attempts_field: attempts + 1,
            })
            return False, _("Incorrect OTP.")

        reset_token = self._lb_generate_reset_token()

        self.sudo().write({
            "lb_email_otp_hash": False,
            "lb_email_otp_expiry": False,
            "lb_email_otp_attempts": 0,

            "lb_whatsapp_otp_hash": False,
            "lb_whatsapp_otp_expiry": False,
            "lb_whatsapp_otp_attempts": 0,

            "lb_reset_token_hash": self._lb_hash_value(reset_token),
            "lb_reset_token_expiry": now + timedelta(minutes=10),
        })

        return True, reset_token

    def _lb_reset_password_with_token(self, reset_token, new_password):
        self.ensure_one()

        if not reset_token or not new_password:
            return False, _("Reset token and new password are required.")

        if len(new_password) < 10:
            return False, _("Password must contain at least 10 characters.")

        if len(new_password) > 256 or len(reset_token) > 256:
            return False, _("Invalid request.")

        stored_hash = self.lb_reset_token_hash
        expiry = self.lb_reset_token_expiry
        now = fields.Datetime.now()

        if (
            not stored_hash
            or not expiry
            or now > expiry
            or not hmac.compare_digest(
                stored_hash,
                self._lb_hash_value(reset_token),
            )
        ):
            return False, _("Invalid or expired reset token.")

        self.sudo().write({
            "password": new_password,

            "lb_reset_token_hash": False,
            "lb_reset_token_expiry": False,

            "lb_email_otp_hash": False,
            "lb_email_otp_expiry": False,
            "lb_email_otp_attempts": 0,

            "lb_whatsapp_otp_hash": False,
            "lb_whatsapp_otp_expiry": False,
            "lb_whatsapp_otp_attempts": 0,
        })

        return True, _("Password has been reset successfully.")