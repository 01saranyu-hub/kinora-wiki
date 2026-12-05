"""Bilingual 404 page (MkDocs hook, used with overrides/404.html).

With two languages the theme renders 404.html using whatever page was handled last,
so its language switcher and logo point at that page. Point them at the home pages.
"""
import re
from urllib.parse import urlsplit


def on_post_template(output_content, template_name, config):
    if template_name != "404.html":
        return output_content
    base = re.sub(r"en/$", "", urlsplit(config["site_url"]).path)
    homes = {"th": base + "index.html", "en": base + "en/index.html"}

    def retarget(match):
        tag = match.group(0)
        lang = re.search(r'hreflang="?(th|en)\b', tag)
        if lang:
            target = homes[lang.group(1)]
        elif "md-logo" in tag:
            target = homes["th"]
        else:
            return tag
        return re.sub(r'\bhref=("[^"]*"|[^\s>]+)', f'href="{target}"', tag, count=1)

    html = re.sub(r"<(?:a|link)\b[^>]*>", retarget, output_content)
    html = re.sub(r'<html lang="?en"?', '<html lang="th"', html, count=1)
    return html.replace("__HOME_TH__", homes["th"]).replace("__HOME_EN__", homes["en"])
