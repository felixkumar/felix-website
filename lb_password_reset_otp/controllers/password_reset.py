import json
import logging
import re
import urllib.error
import urllib.request

from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)


class LBPasswordResetController(http.Controller):

    def _response(self, data, status=200):
        return request.make_json_response(data, status=status)

    def _get_payload(self):
        data = request.httprequest.get_json(silent=True)
        return data if isinstance(data, dict) else {}

    def _find_user(self, login):
        if not isinstance(login, str) or not login.strip():
            return request.env["res.users"]

        return request.env["res.users"].sudo().search(
            [
                ("login", "=", login.strip()),
                ("active", "=", True),
            ],
            limit=1,
        )

    def _valid_login(self, login):
        return (
            isinstance(login, str)
            and 0 < len(login.strip()) <= 255
        )

    def _generic_send_response(self):
        return self._response({
            "success": True,
            "message": (
                "If the account is eligible, an OTP will be sent "
                "to its registered contact details."
            ),
        })

    # EMAIL DELIVERY

    def _send_email_otp(self, user, otp):
        if not user or not user.email:
            _logger.warning("Email OTP: User or email address is missing.")
            return False

        try:
            body = """
                <div>
                    <h3>Password Reset Verification</h3>
                    <p>Your password reset OTP is:</p>
                    <h2 style="color:#2563eb;">%s</h2>
                    <p>This OTP expires in 5 minutes.</p>
                    <p>If you did not request this, please ignore this email.</p>
                </div>
            """ % otp

            email_from = (
                request.env["ir.config_parameter"]
                .sudo()
                .get_param("mail.default.from")
            )

            if not email_from:
                _logger.error(
                    "Email OTP failed: mail.default.from is not configured."
                )
                return False

            mail = request.env["mail.mail"].sudo().create({
                "subject": "LB Mart - Password Reset OTP",
                "email_from": email_from,
                "email_to": user.email,
                "body_html": body,
                "auto_delete": False,
            })

            mail.send(raise_exception=True)

            _logger.info(
                "Email OTP processing completed for user ID %s.",
                user.id,
            )
            return True

        except Exception:
            _logger.exception(
                "Email OTP sending failed for user ID %s.",
                user.id,
            )
            return False

    # WHATSAPP DELIVERY

    def _normalize_phone(self, phone):
        if not isinstance(phone, str):
            return False

        phone = phone.strip()

        if not re.fullmatch(r"\+[1-9][0-9]{7,14}", phone):
            return False

        return phone[1:]

    def _send_whatsapp_otp(self, user, otp):
        ICP = request.env["ir.config_parameter"].sudo()

        access_token = ICP.get_param(
            "lb_password_reset_otp.whatsapp_access_token"
        )

        phone_number_id = ICP.get_param(
            "lb_password_reset_otp.whatsapp_phone_number_id"
        )

        api_version = ICP.get_param(
            "lb_password_reset_otp.whatsapp_api_version"
        )

        template_name = ICP.get_param(
            "lb_password_reset_otp.whatsapp_template_name"
        )

        language_code = ICP.get_param(
            "lb_password_reset_otp.whatsapp_language_code"
        ) or "en"

        if not all([
            access_token,
            phone_number_id,
            api_version,
            template_name,
        ]):
            _logger.error("WhatsApp OTP configuration is incomplete.")
            return False

        if not re.fullmatch(r"v[0-9]+\.[0-9]+", api_version):
            _logger.error("Invalid WhatsApp Graph API version.")
            return False

        phone = (
            user.partner_id.mobile
            or user.partner_id.phone
        )

        recipient = self._normalize_phone(phone)

        if not recipient:
            return False

        url = (
            "https://graph.facebook.com/"
            + api_version
            + "/"
            + phone_number_id
            + "/messages"
        )

        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": recipient,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {
                    "code": language_code,
                },
                "components": [
                    {
                        "type": "body",
                        "parameters": [
                            {
                                "type": "text",
                                "text": otp,
                            }
                        ],
                    }
                ],
            },
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": "Bearer " + access_token,
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=15) as response:
                result = json.loads(
                    response.read().decode("utf-8")
                )
                return bool(result.get("messages"))

        except (
            urllib.error.HTTPError,
            urllib.error.URLError,
            TimeoutError,
            ValueError,
        ):
            _logger.exception("WhatsApp OTP delivery failed.")
            return False

    # 1. SEND EMAIL OTP

    @http.route(
        "/api/forgot-password/send-email-otp",
        type="http",
        auth="public",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    def send_email_otp(self, **kwargs):

        data = self._get_payload()
        login = data.get("login")

        if not self._valid_login(login):
            return self._response({
                "success": False,
                "message": "Invalid request.",
            }, 400)

        user = self._find_user(login)

        if user and user.email:
            try:
                success, result = user._lb_create_otp("email")

                if success:
                    delivered = self._send_email_otp(user, result)

                    if not delivered:
                        user.sudo().write({
                            "lb_email_otp_hash": False,
                            "lb_email_otp_expiry": False,
                            "lb_email_otp_attempts": 0,
                            "lb_email_otp_last_sent": False,
                        })

            except Exception:
                _logger.exception("Email OTP processing failed.")

        return self._generic_send_response()

    # 2. VERIFY EMAIL OTP

    @http.route(
        "/api/forgot-password/verify-email-otp",
        type="http",
        auth="public",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    def verify_email_otp(self, **kwargs):

        data = self._get_payload()

        login = data.get("login")
        otp = data.get("otp")

        if (
            not self._valid_login(login)
            or not isinstance(otp, str)
            or not re.fullmatch(r"[0-9]{6}", otp)
        ):
            return self._response({
                "success": False,
                "message": "Invalid request.",
            }, 400)

        user = self._find_user(login)

        if not user:
            return self._response({
                "success": False,
                "message": "Invalid or expired OTP.",
            }, 400)

        try:
            success, result = user._lb_verify_otp("email", otp)

            if not success:
                return self._response({
                    "success": False,
                    "message": result,
                }, 400)

            return self._response({
                "success": True,
                "message": "Email OTP verified successfully.",
                "reset_token": result,
                "expires_in": 600,
            })

        except Exception:
            _logger.exception("Email OTP verification failed.")

            return self._response({
                "success": False,
                "message": "Unable to verify email OTP.",
            }, 500)

    # 3. SEND WHATSAPP OTP

    @http.route(
        "/api/forgot-password/send-whatsapp-otp",
        type="http",
        auth="public",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    def send_whatsapp_otp(self, **kwargs):

        data = self._get_payload()
        login = data.get("login")

        if not self._valid_login(login):
            return self._response({
                "success": False,
                "message": "Invalid request.",
            }, 400)

        user = self._find_user(login)

        if user:
            try:
                success, result = user._lb_create_otp("whatsapp")

                if success:
                    delivered = self._send_whatsapp_otp(user, result)

                    if not delivered:
                        user.sudo().write({
                            "lb_whatsapp_otp_hash": False,
                            "lb_whatsapp_otp_expiry": False,
                            "lb_whatsapp_otp_attempts": 0,
                            "lb_whatsapp_otp_last_sent": False,
                        })

            except Exception:
                _logger.exception("WhatsApp OTP processing failed.")

        return self._generic_send_response()

    # 4. VERIFY WHATSAPP OTP

    @http.route(
        "/api/forgot-password/verify-whatsapp-otp",
        type="http",
        auth="public",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    def verify_whatsapp_otp(self, **kwargs):

        data = self._get_payload()

        login = data.get("login")
        otp = data.get("otp")

        if (
            not self._valid_login(login)
            or not isinstance(otp, str)
            or not re.fullmatch(r"[0-9]{6}", otp)
        ):
            return self._response({
                "success": False,
                "message": "Invalid request.",
            }, 400)

        user = self._find_user(login)

        if not user:
            return self._response({
                "success": False,
                "message": "Invalid or expired OTP.",
            }, 400)

        try:
            success, result = user._lb_verify_otp("whatsapp", otp)

            if not success:
                return self._response({
                    "success": False,
                    "message": result,
                }, 400)

            return self._response({
                "success": True,
                "message": "WhatsApp OTP verified successfully.",
                "reset_token": result,
                "expires_in": 600,
            })

        except Exception:
            _logger.exception("WhatsApp OTP verification failed.")

            return self._response({
                "success": False,
                "message": "Unable to verify WhatsApp OTP.",
            }, 500)

    # 5. RESET PASSWORD

    @http.route(
        "/api/forgot-password/reset",
        type="http",
        auth="public",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    def reset_password(self, **kwargs):

        data = self._get_payload()

        login = data.get("login")
        reset_token = data.get("reset_token")
        new_password = data.get("new_password")

        if (
            not self._valid_login(login)
            or not isinstance(reset_token, str)
            or not isinstance(new_password, str)
            or not reset_token
            or not new_password
            or len(reset_token) > 256
            or len(new_password) > 256
        ):
            return self._response({
                "success": False,
                "message": "Invalid request.",
            }, 400)

        user = self._find_user(login)

        if not user:
            return self._response({
                "success": False,
                "message": "Invalid or expired reset token.",
            }, 400)

        try:
            success, message = user._lb_reset_password_with_token(
                reset_token,
                new_password,
            )

            if not success:
                return self._response({
                    "success": False,
                    "message": message,
                }, 400)

            return self._response({
                "success": True,
                "message": message,
            })

        except Exception:
            _logger.exception("Password reset failed.")

            return self._response({
                "success": False,
                "message": "Unable to reset password.",
            }, 500)