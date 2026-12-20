from . import models, controllers


def uninstall_hook(env):
    env['product.pricelist.item'].sudo().search([('lb_campaign_id', '!=', False)]).unlink()
