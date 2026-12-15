"""Route-bound public presentation. Never rewrite published manuscript text."""
import re
from pathlib import Path

HERO_PERCH = "<span class=\"nh-hero-perch\" data-butterfly-perch aria-hidden=\"true\"></span>"
OPENING_ART = "<figure class=\"nh-opening-art\" aria-hidden=\"true\"><img class=\"nh-opening-image\" src=\"preview/covers/harta-bersama-bukan-seluruhnya-warisan.webp?v=06bdc0ee19\" alt=\"\" width=\"1200\" height=\"900\" fetchpriority=\"high\" decoding=\"async\"></figure>"
VERSION = '20261214-coral1'


def index_cover(match):
    slug = match[2]
    cover = Path(__file__).resolve().parents[1] / 'preview' / 'covers' / (slug + '.webp')
    if not cover.is_file():
        return match[0]
    return f'<img class="nh-index-cover" src="preview/covers/{slug}.webp" alt="" width="112" height="84" loading="lazy" decoding="async">' + match[0]


def reconstruct_public(html, path):
    if 'http-equiv="refresh"' in html:
        return html
    journal = path.startswith('artikel/')
    surface, theme, color = ('journal', 'dark', '#0B0B0B') if journal else ('public', 'dark', '#0B0B0B')
    prefix = re.search(r'href="([^"]*)preview/(?:publication|landing-bundle)\.css(?:\?[^"]*)?"', html).group(1)
    html = html.replace('<html lang="id">', f'<html lang="id" data-surface="{surface}" data-theme="{theme}">', 1)
    html = re.sub(r'(<meta name="theme-color" content=")[^"]+(")', lambda m: m[1]+color+m[2], html, count=1)
    html = re.sub(r'<script>document\.documentElement\.dataset\.theme=[\s\S]*?</script>', '', html, count=1)
    html = re.sub(r'<button\b[^>]*\bdata-theme-toggle\b[^>]*>[\s\S]*?</button>', '', html)
    html = re.sub(r'(<script src="[^"]*theme/nalar-hakim/assets/site\.js)(?:\?[^"]*)?(")', lambda m:m[1]+'?v='+VERSION+m[2],html)
    if path == 'index.html':
        html = html.replace('<div class="landing-hero-stage">', '<div class="landing-hero-stage" data-nature-scene>' + OPENING_ART, 1)
        html = html.replace("<h2 class=\"landing-hero-statement\">Hukum selalu tidak pernah selesai.</h2>", "<h2 class=\"landing-hero-statement\"><span>Hukum selalu</span> <span>tidak pernah</span> <em>selesai.</em></h2>", 1)
        html = re.sub(r'<figure class="nature-scene scale-scene"[\s\S]*?</figure>', lambda _:HERO_PERCH, html, count=1)
        html = re.sub(r'<script>\s*/\* Mobile editorial motion:[\s\S]*?</script>', '', html, count=1)
        html = re.sub(r'(<script src="[^"]*preview/hero-companions\.js)(?:\?[^"]*)?(")', lambda m:m[1]+'?v='+VERSION+m[2],html)
    if journal:
        toc = re.search(r'<details class="article-toc"[^>]*>[\s\S]*?</details>', html)
        if toc:
            html = html.replace(toc[0], '', 1).replace('<div class="article-content">',toc[0].replace(' open>','>')+'<div class="article-content">',1)
        html = html.replace('</head>',f'<link rel="stylesheet" href="{prefix}preview/butterfly.css?v={VERSION}"><script src="{prefix}preview/butterfly.js?v={VERSION}" defer></script></head>',1)
    reconstruction_version = '20261214-dotwave3' if journal else VERSION
    html = html.replace('</head>',f'<link rel="stylesheet" href="{prefix}preview/reconstruction.css?v={reconstruction_version}"></head>',1)
    if journal:
        html = html.replace('</head>',f'<script src="{prefix}preview/journal-wave.js?v=20261214-dotwave3" defer></script></head>',1)
    if path == 'index.html':
        html = re.sub(r'(<a class="nh-catalog-title" href="artikel/([a-z0-9-]+)/">)', index_cover, html)
        html = html.replace('</head>',f'<link rel="stylesheet" href="{prefix}preview/landing-revision.css?v=20261214-donation1"></head>',1)
    html = html.replace('</head>',f'<link rel="stylesheet" href="{prefix}preview/editorial-controls.css?v=20261214-controls1"></head>',1)
    if journal or path == 'index.html':
        html = html.replace('</head>',f'<link rel="stylesheet" href="{prefix}preview/infinite-dialectic.css?v=20261215-dialectic1"><script src="{prefix}preview/infinite-dialectic.js?v=20261215-dialectic1" defer></script></head>',1)
    return html
