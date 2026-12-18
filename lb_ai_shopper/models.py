import os
import logging

from odoo import models

_logger = logging.getLogger(__name__)

# Check during Odoo module loading
_logger.warning("LB AI SHOPPER MODULE LOADED")

_logger.warning(
    "OPENAI KEY CONFIGURED: %s",
    bool(os.getenv('LB_SHOPPER_OPENAI_KEY'))
)


class Website(models.Model):
    _inherit = 'website'

    def _lb_ai_available(self):

        api_key = os.getenv('LB_SHOPPER_OPENAI_KEY')

        _logger.warning("AI FUNCTION CALLED")
        _logger.warning("API KEY AVAILABLE: %s", bool(api_key))
        _logger.warning("USER ID: %s", self.env.user.id)
        _logger.warning(
            "PUBLIC USER: %s",
            self.env.user._is_public()
        )

        return bool(api_key) and not self.env.user._is_public()