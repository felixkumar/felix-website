
{
    "name": "LB Password Reset OTP",
    "version": "18.0.1.0.0",
    "summary": "Password reset using Email and WhatsApp OTP",
    "description": """
        LB Password Reset OTP

        Features:
        - Email OTP
        - WhatsApp OTP using Meta Cloud API
        - OTP verification
        - Secure password reset API
        - OTP expiry and attempt limits
        - Admin configuration
    """,
    "category": "Tools",
    "author": "LB Mart",
    "license": "LGPL-3",
    "depends": [
        "base",
        "mail",
    ],
    "data": [
        "views/res_users_views.xml",
        # "views/res_config_settings_views.xml",
    ],
    "installable": True,
    "application": True,
    "auto_install": False,
}
