"""Route-bound public presentation. Never rewrite published manuscript text."""
import re
from pathlib import Path

HERO_PERCH = "<span class=\"nh-hero-perch\" data-butterfly-perch aria-hidden=\"true\"></span>"
OPENING_ART = "<figure class=\"nh-opening-art\" aria-hidden=\"true\"><div class=\"nh-mind-object\"><img class=\"nh-opening-image\" src=\"preview/art/fragmented-mind.svg?v=20261215-mind1\" alt=\"\" width=\"820\" height=\"740\" fetchpriority=\"high\" decoding=\"async\"><svg class=\"nh-mind-fragments\" viewBox=\"0 0 820 740\" aria-hidden=\"true\" focusable=\"false\"><g class=\"nh-mind-shard nh-mind-shard-a\"><path fill=\"#251b1c\" d=\"M482 45 562 19 626 45 591 78 531 64Z\"/><path fill=\"#be8066\" d=\"M482 45 562 19 626 45 557 47 531 64Z\"/><path fill=\"#773b34\" d=\"M557 47 626 45 591 78 531 64Z\"/><path fill=\"none\" stroke=\"#f0b49a\" stroke-opacity=\".65\" d=\"M482 45 562 19 626 45\"/></g><g class=\"nh-mind-shard nh-mind-shard-b\"><path fill=\"#261b1d\" d=\"M664 125 737 107 773 147 738 221 680 188Z\"/><path fill=\"#ce8e74\" d=\"M664 125 737 107 724 162 680 188Z\"/><path fill=\"#8b4940\" d=\"M737 107 773 147 738 221 724 162Z\"/><path fill=\"#38292a\" d=\"M680 188 724 162 738 221Z\"/><path fill=\"none\" stroke=\"#ecac95\" stroke-opacity=\".55\" d=\"M664 125 737 107 773 147\"/></g><g class=\"nh-mind-shard nh-mind-shard-c\"><path fill=\"#272224\" d=\"M681 319 739 296 766 339 722 395 674 369Z\"/><path fill=\"#a76350\" d=\"M681 319 739 296 715 345 674 369Z\"/><path fill=\"#5c3735\" d=\"M739 296 766 339 722 395 715 345Z\"/><path fill=\"#342b2b\" d=\"M674 369 715 345 722 395Z\"/><path fill=\"none\" stroke=\"#dd9b81\" stroke-opacity=\".5\" d=\"M681 319 739 296 766 339\"/></g></svg></div></figure>"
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
        html = html.replace('</head>',f'<link rel="stylesheet" href="{prefix}preview/landing-revision.css?v=20261215-mind1"></head>',1)
    html = html.replace('</head>',f'<link rel="stylesheet" href="{prefix}preview/editorial-controls.css?v=20261214-controls1"></head>',1)
    if journal:
        html = html.replace('</head>',f'<link rel="stylesheet" href="{prefix}preview/infinite-dialectic.css?v=20261215-dialectic3"><script src="{prefix}preview/infinite-dialectic.js?v=20261215-dialectic3" defer></script></head>',1)
    return html
