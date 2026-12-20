import os
import time
from collections import OrderedDict
from threading import Lock
import requests
from PIL import Image
from odoo import http
from odoo.http import request
from odoo.addons.lb_live_search.lexicon import normalize
from .engine import queries, read_handwriting

_lock=Lock()
_usage=OrderedDict()


def allow(key,limit):
    minute=int(time.monotonic()//60)
    with _lock:
        then,count=_usage.pop(key,(minute,0))
        count=count+1 if then==minute else 1
        _usage[key]=(minute,count)
        if len(_usage)>4096:
            _usage.popitem(last=False)
        return count<=limit


def accessible():
    site=request.website
    if request.env.user._is_public():
        if getattr(site,'ecommerce_access','everyone') in ('logged_in','logged_in_users'):
            return False
        for name in ('has_ecommerce_access','_has_ecommerce_access'):
            check=getattr(site,name,None)
            if callable(check) and not check():
                return False
    return True


class PhotoShopping(http.Controller):
    @http.route('/market/list',type='http',auth='public',website=True,
                methods=['GET','POST'],csrf=True,sitemap=False)
    def shopping(self,**kw):
        if not accessible():
            return request.redirect('/web/login?redirect=/market/list')
        ctx={'rows':[], 'error':'','text':'','can_ai':bool(os.getenv('LB_PHOTO_OPENAI_KEY')) and not request.env.user._is_public()}
        if request.httprequest.method=='POST':
            value=request.httprequest.form.get('groceries','')
            ctx['text']=value[:1600]
            if not allow(('match',request.httprequest.remote_addr),12):
                ctx['error']='Please wait a minute before searching again.'
            else:
                try:
                    lines=queries(value)
                except ValueError:
                    ctx['error']='Use 1–12 product names, one per line. Each line needs 2–80 characters and at most 8 words.'
                else:
                    site=request.website
                    base=site.sale_product_domain()+[('is_published','=',True)]
                    for label,term in lines:
                        domain=list(base)
                        for word in term.split():
                            token=normalize(word).strip()
                            if token:
                                domain.extend(['|',('name','ilike',word),('lb_search_index','ilike',token)])
                        products=request.env['product.template'].search(domain,limit=3,order='website_sequence,id') if len(domain)>len(base) else request.env['product.template']
                        ctx['rows'].append((label,products))
        result=request.render('lb_photo_shopping.page',ctx)
        result.headers['Cache-Control']='private, no-store'
        return result

    @http.route('/lb/photo/handwriting',type='json',auth='user',website=True,
                methods=['POST'],sitemap=False)
    def handwriting(self,photo='',consent=False,token='',**kw):
        key=os.getenv('LB_PHOTO_OPENAI_KEY')
        if not (key and consent is True and isinstance(token,str) and token and
                request.validate_csrf(token) and accessible() and not request.env.user._is_public()):
            return {'error':'Handwriting recognition unavailable. Refresh or type your list.'}
        if not allow(('user',request.env.uid),3) or not allow(('total',),12):
            return {'error':'Please wait a minute before trying again.'}
        try:
            text=read_handwriting(photo,key)
        except (ValueError,KeyError,TypeError,OSError,AttributeError,Image.DecompressionBombError,requests.RequestException):
            return {'error':'Could not read the photo. Try a clearer list or type the items.'}
        if not text or len(text)>1600:
            return {'error':'Please use a smaller, clearer list or type the items.'}
        return {'text':text}
