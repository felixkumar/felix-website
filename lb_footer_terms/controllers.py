import re
from odoo import http
from odoo.http import request
from odoo.tools import html2plaintext


class LBTerms(http.Controller):
    @http.route('/market/terms', type='http', auth='public', website=True,
                methods=['GET'], sitemap=True)
    def terms(self, **kwargs):
        value = request.env['ir.config_parameter'].sudo().get_param(
            'lbmart_delivery.terms_and_conditions', default=''
        ) or ''
        if re.search(r'<(?:p|div|br|h[1-6]|ol|ul|li|strong|span|html|section|table|b|a)\b[^>]*>', value, re.I):
            value = html2plaintext(value)
        return request.render('lb_footer_terms.page', _document(value or ''))


def _document(text):
    intro, sections = [], []
    lines = intro
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        # Support numbered headings and Markdown headings followed by inline prose.
        bold = re.match(r'^\*\*(.+?)\*\*(.*)$', line)
        title = (bold[1] if bold else line).strip()
        if re.fullmatch(r'(?:#+\s*)?terms\s*(?:and|&)\s*conditions', title, re.I):
            if bold and bold[2].strip():
                lines.append(bold[2].strip())
            continue
        if len(title) <= 120 and (re.match(r'^(?:#{1,6}\s+|\d{1,3}[.):\-]\s*[^\d\s])', title)
                                  or (bold and not bold[2].strip() and not title.lower().startswith('last updated'))):
            lines = []
            sections.append(dict(title=title.lstrip('# ').strip(), body=lines,
                                 anchor='term-%d' % (len(sections) + 1)))
            line = bold[2].strip() if bold else ''
        if line:
            lines.append(re.sub(r'\*\*(.+?)\*\*', r'\1', line))
    return dict(intro=intro, sections=sections)
