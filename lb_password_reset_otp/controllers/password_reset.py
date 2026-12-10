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

            body = """
            <div style="margin:0; padding:30px 12px; background-color:#f4f6f9;
                        font-family:Arial,Helvetica,sans-serif;">

                <div style="max-width:560px; margin:0 auto; background:#ffffff;
                            border-radius:12px; overflow:hidden;
                            border:1px solid #e8eaf0;">

                    <!-- Header -->
                    <div style="background:#173f35; padding:28px 25px;
                                text-align:center; color:#ffffff;">

                        <h1 style="margin:0; font-size:26px;
                                   font-weight:700; letter-spacing:1px;">
                            LB MART
                        </h1>

                        <p style="margin:8px 0 0; font-size:13px;
                                  color:#d7e8df;">
                            Your Everyday Shopping Partner
                        </p>
                    </div>

                    <!-- Main Content -->
                    <div style="padding:32px 28px; color:#333333;">

                        <h2 style="margin:0 0 18px; font-size:22px;
                                   color:#202b26;">
                            Password Reset Verification
                        </h2>

                        <p style="font-size:15px; line-height:1.7;">
                            Hello %s,
                        </p>

                        <p style="font-size:15px; line-height:1.7;">
                            We received a request to reset the password
                            associated with your LB Mart account.
                            Please use the verification code below to continue.
                        </p>

                        <!-- OTP Box -->
                        <div style="margin:28px 0; padding:24px 15px;
                                    background:#f1f7f3; border:1px solid #dcebe1;
                                    border-radius:10px; text-align:center;">

                            <p style="margin:0 0 12px; font-size:12px;
                                      color:#64746b; text-transform:uppercase;
                                      letter-spacing:2px;">
                                Your One-Time Password
                            </p>

                            <div style="font-size:34px; font-weight:700;
                                        letter-spacing:9px; color:#173f35;">
                                %s
                            </div>

                            <p style="margin:14px 0 0; font-size:13px;
                                      color:#d97706;">
                                ⏱ Valid for 5 minutes only
                            </p>
                        </div>

                        <p style="font-size:14px; line-height:1.7;
                                  color:#555555;">
                            For your security, never share this OTP with anyone.
                            Our team will never ask you to disclose your OTP.
                        </p>

                        <!-- Security Notice -->
                        <div style="margin-top:24px; padding:16px;
                                    background:#fff8ed;
                                    border-left:4px solid #e9a23b;
                                    border-radius:4px;">

                            <p style="margin:0 0 6px; font-size:14px;
                                      font-weight:bold; color:#805515;">
                                Security Notice
                            </p>

                            <p style="margin:0; font-size:13px;
                                      line-height:1.6; color:#765f3e;">
                                If you did not request a password reset,
                                please ignore this email. Your existing
                                password will remain unchanged.
                            </p>
                        </div>

                        <p style="margin-top:30px; font-size:14px;
                                  line-height:1.7;">
                            Regards,<br/>
                            <strong>LB Mart Support Team</strong>
                        </p>
                    </div>

                    <!-- Footer -->
                    <div style="padding:18px 20px; background:#f7f8fa;
                                text-align:center; border-top:1px solid #eeeeee;">

                        <p style="margin:0; font-size:12px; color:#858585;">
                            © LB Mart. All rights reserved.
                        </p>

                        <p style="margin:7px 0 0; font-size:11px;
                                  color:#999999;">
                            This is an automated security notification.
                            Please do not reply to this email.
                        </p>
                    </div>

                </div>
            </div>
            """ % (user.name or "Customer", otp)

            mail = request.env["mail.mail"].sudo().create({
                "subject": "LB Mart | Your Password Reset Verification Code",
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

        # Validate login
        if not self._valid_login(login):
            return self._response({
                "success": False,
                "message": "Please provide a valid email address.",
            }, 400)

        # Find user in database
        user = self._find_user(login)

        # User does not exist
        if not user:
            return self._response({
                "success": False,
                "message": "User does not exist.",
            }, 404)

        # User exists but email is missing
        if not user.email:
            return self._response({
                "success": False,
                "message": "No email address is registered for this account.",
            }, 400)

        try:
            success, result = user._lb_create_otp("email")

            if not success:
                return self._response({
                    "success": False,
                    "message": "Unable to generate OTP. Please try again later.",
                }, 429)

            delivered = self._send_email_otp(user, result)

            if not delivered:
                user.sudo().write({
                    "lb_email_otp_hash": False,
                    "lb_email_otp_expiry": False,
                    "lb_email_otp_attempts": 0,
                    "lb_email_otp_last_sent": False,
                })

                return self._response({
                    "success": False,
                    "message": "Unable to send OTP. Please try again later.",
                }, 500)

            return self._response({
                "success": True,
                "message": "OTP sent successfully to your registered email address.",
            })

        except Exception:
            _logger.exception("Email OTP processing failed.")
            return self._response({
                "success": False,
                "message": "Something went wrong. Please try again later.",
            }, 500)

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

    def _send_password_changed_email(self, user):
        if not user or not user.email:
            _logger.warning(
                "Password change notification skipped: email missing for user ID %s.",
                user.id if user else "Unknown",
            )
            return False

        try:
            email_from = (
                    request.env["ir.config_parameter"]
                    .sudo()
                    .get_param("mail.default.from")
                    or "noreply@lbfreshbasket.com"
            )

            if not email_from:
                _logger.error(
                    "Password change notification failed: sender email not configured."
                )
                return False

            body = """
            <div style="margin:0; padding:30px; background-color:#f4f6f8;
                        font-family:Arial,sans-serif;">

                <div style="max-width:600px; margin:auto; background:#ffffff;
                            border-radius:12px; overflow:hidden;">

                    <div style="background:#198754; padding:25px;
                                text-align:center; color:#ffffff;">
                        <h1 style="margin:0; font-size:25px;">
                            🔐 Password Changed Successfully
                        </h1>
                        <p style="margin:10px 0 0;">
                            Your LB Mart account is now updated.
                        </p>
                    </div>

                    <div style="padding:30px; color:#333333;">

                        <h2 style="font-size:20px;">
                            Hello %s,
                        </h2>

                        <p style="font-size:15px; line-height:1.7;">
                            ✅ Your LB Mart account password has been
                            successfully changed.
                        </p>

                        <p style="font-size:15px; line-height:1.7;">
                            You can now log in using your new password.
                        </p>

                        <div style="background:#fff8e5; border-left:4px solid #f0ad4e;
                                    padding:15px; margin:25px 0;">
                            <strong>⚠️ Security Notice</strong>
                            <p style="margin-bottom:0; line-height:1.6;">
                                If you did not make this change, please contact
                                LB Mart support immediately and secure your account.
                            </p>
                        </div>

                        <p style="font-size:14px; color:#666666;">
                            For your security, we never include your password
                            in email notifications.
                        </p>

                        <p style="margin-top:30px;">
                            Thank you,<br/>
                            <strong>LB Mart Support Team</strong>
                        </p>

                    </div>

                    <div style="background:#f4f6f8; padding:15px;
                                text-align:center; color:#888888;
                                font-size:12px;">
                        © LB Mart | Account Security Notification
                    </div>

                </div>
            </div>
            """ % (user.name or "Customer")

            mail = request.env["mail.mail"].sudo().create({
                "subject": "LB Mart - Password Changed Successfully",
                "email_from": email_from,
                "email_to": user.email,
                "body_html": body,
                "auto_delete": False,
            })

            mail.send(raise_exception=True)

            _logger.info(
                "Password change notification processed for user ID %s.",
                user.id,
            )

            return True

        except Exception:
            _logger.exception(
                "Password change notification failed for user ID %s.",
                user.id,
            )
            return False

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

        # Validate request
        if (
                not self._valid_login(login)
                or not isinstance(reset_token, str)
                or not reset_token.strip()
                or not isinstance(new_password, str)
        ):
            return self._response({
                "success": False,
                "message": "Invalid request.",
            }, 400)

        # Password validation
        if len(new_password) < 10:
            return self._response({
                "success": False,
                "message": "Password must contain at least 10 characters.",
            }, 400)

        # Find user
        user = self._find_user(login)

        if not user:
            return self._response({
                "success": False,
                "message": "Invalid or expired reset token.",
            }, 400)

        try:
            # Validate reset token and update password
            success, result = user._lb_reset_password_with_token(
                reset_token.strip(),
                new_password,
            )

            if not success:
                return self._response({
                    "success": False,
                    "message": result,
                }, 400)
            self._send_password_changed_email(user)
            return self._response({
                "success": True,
                "message": "Password changed successfully.",
            })

        except Exception:
            _logger.exception("Password reset failed.")

            return self._response({
                "success": False,
                "message": "Unable to reset password. Please try again.",
            }, 500)
