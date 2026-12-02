"""Editorial UI cleanup shared by the static preview and VPS exporter build.
Keep published manuscripts, real covers, article codes, links and accessible controls.
"""
import json
import re
from pathlib import Path

RULES = json.loads(Path(__file__).with_name("reading-cleanup.json").read_text(encoding="utf-8"))
PROGRESS = Path(__file__).with_name("reading-progress.js").read_text(encoding="utf-8")
BALANCE = Path(__file__).with_name("mobile-balance.js").read_text(encoding="utf-8")
CASUAL_PAGES = ["index.html","tentang.html","kirim-naskah.html","kebijakan-redaksi.html"]

def published_art(slug, class_name):
    # Only use the actual matching published artwork; new articles without
    # artwork get a text-only entry, never a fabricated decorative thumbnail.
    if not re.fullmatch(r'[a-z0-9-]+', slug):
        return ''
    path = f'preview/covers/{slug}.webp'
    if not (Path(__file__).resolve().parents[1] / path).is_file():
        return ''
    return f'<img class="{class_name}" src="{path}" alt="" loading="lazy" decoding="async">'


def enhance_gallery(html, path):
    if path == 'index.html':
        def add_art(match):
            section = match.group(0)
            slug = re.search(r'<blockquote cite="artikel/([a-z0-9-]+)/"', section)
            image = published_art(slug.group(1), 'nh-quote-image') if slug else ''
            return section.replace('</section>', '<figure class="nh-quote-art" aria-hidden="true">' + image + '</figure>\n</section>', 1) if image else section
        html = re.sub(r'<section class="quote-portal landing-shell"[\s\S]*?</section>', add_art, html, count=1)
        html = html.replace('Di sini kita membaca dan mempertanyakan hukum. Semua tulisan gratis dibaca. Kalau punya gagasan, kirim tulisan tanpa nama, gelar, jabatan, atau instansi.', 'Baca esai, telaah peristiwa, dan bedah putusan. Gratis, tanpa akun. Punya tulisan? Kirim dengan nama samaran.')
    if path == 'beranda.html':
        def add_thumb(match):
            article = match.group(0)
            slug = re.search(r'href="artikel/([a-z0-9-]+)/"', article)
            image = published_art(slug.group(1), 'nh-rail-art') if slug else ''
            return article.replace('<article class="rail-story">', '<article class="rail-story">' + image, 1) if image else article
        html = re.sub(r'<article class="rail-story">[\s\S]*?</article>', add_thumb, html)
        # Keep the authentic featured excerpt rather than two competing editorial callouts.
        if 'class="nh-mobile-quote"' in html:
            html = re.sub(r'<div class="rail-note">[\s\S]*?</div>', '', html, count=1)
    return html


def refine_landing(html):
    # Preserve all actual manuscript text and article identifiers; make its
    # title (rather than a generic editorial label) the entry point.
    html = re.sub(r'<a class="landing-secondary" href="kirim-naskah\.html">[\s\S]*?</a>', '', html, count=1)
    html = html.replace('Baca esai, telaah peristiwa, dan bedah putusan. Gratis, tanpa akun. Punya tulisan? Kirim dengan nama samaran.', 'Esai, telaah peristiwa, dan bedah putusan. Dibaca gratis, ditulis dengan nama samaran.')
    pattern = r'<div class="quote-portal-copy"><h2 class="eyebrow" id="quote-portal-title">[^<]*</h2>(<blockquote[\s\S]*?</blockquote>)<p class="quote-portal-source">(.*?) · (<a href="[^"]+">[\s\S]*?</a>)</p></div>'
    html = re.sub(pattern, lambda m: '<div class="quote-portal-copy"><p class="quote-portal-source">' + m.group(2) + '</p><h2 class="nh-feature-title" id="quote-portal-title">' + m.group(3) + '</h2>' + m.group(1) + '</div>', html, count=1)
    # Reading comes before submission policy, not a generic about/services funnel.
    manifest = re.search(r'<section id="sikap"[\s\S]*?</section>', html)
    channels = re.search(r'<section id="bentuk"[\s\S]*?</section>', html)
    if manifest and channels and manifest.start() < channels.start():
        html = html[:manifest.start()] + channels.group(0) + html[manifest.end():channels.start()] + manifest.group(0) + html[channels.end():]
    html = html.replace('Mau baca apa?', 'Tiga bentuk tulisan')
    html = html.replace('<p>Mulai dari gagasan, peristiwa, aturan, atau putusan.</p>', '')
    html = html.replace('Punya tulisan?</h2>', 'Kirim tulisan</h2>')
    return html


def clean_reading_ui(html, path):
    for pattern, replacement in RULES:
        replacement = re.sub(r'\$(\d+)', lambda m: r'\g<' + m.group(1) + '>', replacement)
        html = re.sub(pattern, replacement, html)
    if path in CASUAL_PAGES:
        chunks = re.split(r'(<blockquote\b[\s\S]*?</blockquote>)', html)
        html = ''.join(part if i % 2 else re.sub(r'\bAnda\b', 'kamu', part) for i, part in enumerate(chunks))
    motion = '<script>\n' + PROGRESS + '</script>' if path.startswith('artikel/') else ''
    if path in ('index.html', 'beranda.html'):
        motion = '<script>\n' + BALANCE + '</script>'
    if path == 'beranda.html':
        html = html.replace('</div></aside></div><section class="latest-section">', '</div><aside class="nh-mobile-quote"><blockquote cite="artikel/harta-bersama-bukan-seluruhnya-warisan/">Jika hanya penghasilan yang dihitung, pekerjaan merawat keluarga yang memungkinkan seseorang bekerja mudah terabaikan.</blockquote><a href="artikel/harta-bersama-bukan-seluruhnya-warisan/">Kerja yang tidak masuk rekening: menguji pembagian harta bersama</a></aside></aside></div><section class="latest-section">', 1)
    if path == 'index.html':
        toggle = '<button type="button" class="theme-toggle" data-theme-toggle hidden>Terang</button>'
        html = html.replace(toggle, '', 1).replace('</nav>', toggle + '</nav>', 1)
        html = html.replace('Aktifkan gambar untuk satu gerak menimbang.', 'Bidang warna bertemu pada satu poros timbangan.')
        motion += '<link rel="stylesheet" href="preview/hero-companions.css"><script src="preview/hero-companions.js" defer></script>'
    def compact_nav(match):
        nav = match.group(0)
        for full, short in (('Telaah Fenomena', 'Telaah'), ('Bedah Putusan atau Norma', 'Bedah')):
            nav = nav.replace('>' + full + '</a>', ' aria-label="' + full + '"><span class="nh-nav-full">' + full + '</span><span class="nh-nav-short" aria-hidden="true">' + short + '</span></a>')
        return nav
    html = re.sub(r'<nav class="publication-nav"[\s\S]*?</nav>', compact_nav, html)
    if path in ('index.html', 'beranda.html'):
        html = enhance_gallery(html, path)
        motion += '<link rel="stylesheet" href="preview/editorial-gallery.css">'
    if path == 'index.html':
        html = refine_landing(html)
        motion += '<link rel="stylesheet" href="preview/landing-cover.css">'
    return html.replace('</head>', motion + '</head>', 1)
