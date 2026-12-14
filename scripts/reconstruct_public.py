"""Route-bound public presentation. Never rewrite published manuscript text."""
import re

ART = "<figure class=\"nh-manuscript-scene\" data-nature-scene aria-hidden=\"true\"><span class=\"nh-fold nh-fold-back\"></span><span class=\"nh-fold nh-fold-left\"></span><span class=\"nh-fold nh-fold-right\"></span><span class=\"nh-fold nh-fold-edge\"></span><span class=\"nh-manuscript-perch\" data-butterfly-perch></span></figure>"
VERSION = '20261214-coral1'

def reconstruct_public(html, path):
    if 'http-equiv="refresh"' in html:
        return html
    journal = path.startswith('artikel/')
    surface, theme, color = ('journal', 'light', '#FFFFFF') if journal else ('public', 'dark', '#0B0B0B')
    prefix = re.search(r'href="([^"]*)preview/(?:publication|landing-bundle)\.css(?:\?[^"]*)?"', html).group(1)
    html = html.replace('<html lang="id">', f'<html lang="id" data-surface="{surface}" data-theme="{theme}">', 1)
    html = re.sub(r'(<meta name="theme-color" content=")[^"]+(")', lambda m: m[1]+color+m[2], html, count=1)
    html = re.sub(r'<script>document\.documentElement\.dataset\.theme=[\s\S]*?</script>', '', html, count=1)
    html = re.sub(r'<button\b[^>]*\bdata-theme-toggle\b[^>]*>[\s\S]*?</button>', '', html)
    html = re.sub(r'(<script src="[^"]*theme/nalar-hakim/assets/site\.js)(?:\?[^"]*)?(")', lambda m:m[1]+'?v='+VERSION+m[2],html)
    if path == 'index.html':
        html = html.replace("<h2 class=\"landing-hero-statement\">Hukum selalu tidak pernah selesai.</h2>", "<h2 class=\"landing-hero-statement\">Hukum selalu tidak pernah <em>selesai.</em></h2>", 1)
        html = re.sub(r'<figure class="nature-scene scale-scene"[\s\S]*?</figure>', lambda _:ART, html, count=1)
        html = re.sub(r'<script>\s*/\* Mobile editorial motion:[\s\S]*?</script>', '', html, count=1)
        html = re.sub(r'(<script src="[^"]*preview/hero-companions\.js)(?:\?[^"]*)?(")', lambda m:m[1]+'?v='+VERSION+m[2],html)
    if journal:
        toc = re.search(r'<details class="article-toc"[^>]*>[\s\S]*?</details>', html)
        if toc:
            html = html.replace(toc[0], '', 1).replace('<div class="article-content">',toc[0].replace(' open>','>')+'<div class="article-content">',1)
        html = html.replace('</head>',f'<link rel="stylesheet" href="{prefix}preview/butterfly.css?v={VERSION}"><script src="{prefix}preview/butterfly.js?v={VERSION}" defer></script></head>',1)
    return html.replace('</head>',f'<link rel="stylesheet" href="{prefix}preview/reconstruction.css?v={VERSION}"></head>',1)
