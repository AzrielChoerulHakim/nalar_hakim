"""Check public reading pages after intentional retirement of ornamental motion."""
from pathlib import Path
from html.parser import HTMLParser
import re
ROOT=Path(__file__).resolve().parents[1]
pages=list(ROOT.glob('*.html'))+list((ROOT/'artikel').glob('*/index.html'))+list((ROOT/'bentuk').glob('*/index.html'))
count=0
for p in pages:
    html=p.read_text()
    if 'http-equiv="refresh"' in html: continue
    count+=1
    assert not re.search(r'<script src="[^"]*preview/(motion|editorial-motion|article-transitions|nature-scene|desktop-nature)\.js',html),p
    assert ('preview/hero-companions.js' in html) == (p == ROOT/'index.html'), p
    assert ('preview/hero-companions.css' in html) == (p == ROOT/'index.html'), p
    journal = p.parent.parent.name=='artikel'
    assert ('data-surface="journal"' if journal else 'data-surface="public"') in html,p
    assert 'data-theme="dark"' in html,p
    assert 'data-theme-toggle' not in html,p
    assert 'preview/reconstruction.css' in html,p
    assert re.search(r'<link rel="icon" href="[^"]*preview/favicon\.png\?v=[0-9a-f]{10}" type="image/png" sizes="64x64">',html),p
    assert 'preview/favicon.svg' not in html,p
    assert html.count('preview/editorial-controls.css')==1,p
    assert ('preview/butterfly.js' in html) == journal,p
    assert ('preview/journal-wave.js' in html) == journal,p
    assert ('preview/infinite-dialectic.js' in html)==journal,p
    assert ('preview/infinite-dialectic.css' in html)==journal,p
    if p == ROOT/'index.html':
        assert html.count('id="donasi"')==1,p
        assert '<a href="#donasi">Donasi</a>' in html,p
        assert html.index('<section id="kirim"') < html.index('<section id="donasi"') < html.index('<footer class="landing-footer'),p
        expected = re.findall(r'data-copy-address="([^"]+)" data-copy-type="([^"]+)" data-copy-network="([^"]+)"', (ROOT/'beranda.html').read_text())
        actual = re.findall(r'data-copy-address="([^"]+)" data-copy-type="([^"]+)" data-copy-network="([^"]+)"', html)
        assert len(expected)==3 and actual==expected,p
        assert 'nature-pause' not in html, p
        assert 'data-butterfly-perch' in html and 'scale-scene' not in html,p
        assert 'class="nh-manuscript-scene"' not in html,p
        assert 'class="landing-hero-stage" data-nature-scene' in html,p
        assert '<span>Hukum selalu</span> <span>tidak pernah</span> <em>selesai.</em>' in html,p
        assert 'preview/landing-revision.css' in html,p
        assert html.count('class="nh-opening-image"')==1,p
        assert 'preview/art/fragmented-mind.svg' in html,p
        assert html.count('class="nh-mind-shard ') == 3,p
        assert '<figure class="nh-opening-art" aria-hidden="true">' in html,p
        assert 'preview/covers/harta-bersama-bukan-seluruhnya-warisan.webp' not in html.split('<div class="nature-hero-copy">', 1)[0],p
        assert 'fetchpriority="high"' in html,p
        assert html.count('class="nh-index-cover"')>=3,p
        assert 'Aktifkan gambar untuk satu gerak menimbang.' not in html, p
    assert ('preview/editorial-gallery.css' in html) == (p in (ROOT/'index.html', ROOT/'beranda.html')), p
    if p == ROOT/'index.html':
        assert 'class="nh-quote-art"' in html and 'class="nh-quote-image"' in html, p
    if p == ROOT/'beranda.html':
        assert html.count('class="nh-rail-art"') == 2, p
        assert 'class="rail-note"' not in html, p
    assert ('preview/landing-cover.css' in html) == (p == ROOT/'index.html'), p
    if p == ROOT/'index.html':
        assert 'class="landing-secondary"' not in html, p
        assert 'class="landing-brand"' not in html, p
        assert 'class="landing-channel-list nh-catalog"' in html, p
        assert html.count('class="nh-catalog-group"') == 3, p
        assert html.count('class="nh-catalog-title"') >= 3, p
        assert 'class="landing-submission-steps"' not in html, p
        assert 'class="nh-feature-title" id="quote-portal-title"><a href="artikel/' in html, p
        assert html.index('class="quote-portal landing-shell"') < html.index('<section id="bentuk"') < html.index('<section id="sikap"') < html.index('<section id="kirim"'), p
    assert '<svg class="nh-icon' not in html,p
    assert 'data-scale-replay' not in html,p
    assert 'id="gagasan"' not in html,p
    assert '<h1' in html and '<main' in html,p
    if p.parent.parent.name=='artikel':
        assert 'id="sumber-rujukan"' in html,p
print(f'PASS: {count} public pages, gallery companions scoped to landing; core reading landmarks remain')

engine=(ROOT/'preview/hero-companions.js').read_text()
styles=(ROOT/'preview/hero-companions.css').read_text()
assert engine.count("style.setProperty('--visitor-size'")==1, 'Only allocate size when creature enters'
assert not re.search(r'v\.size\s*=',engine), 'No target-driven resize'
assert 'nature-pause' not in engine and 'nature-pause' not in styles, 'No unused pause UI'
print('PASS: fixed companion body dimensions and retired pause control')

# Both engines must spawn one butterfly with stable size; retired art remains unreferenced.
for name in ('hero-companions.js','butterfly.js'):
    src=(ROOT/'preview'/name).read_text()
    assert 'const count=1;' in src and "const kind='butterfly';" in src
    assert src.count("style.setProperty('--visitor-size'")==1
    assert '#EC796B' in src and not re.search(r'v\.size\s*=',src)
print('PASS: fixed Black Coral / White Journal route contract')

# Approved raster favicon, exact PNG header and dimensions.
import struct
icon=(ROOT/'preview/favicon.png').read_bytes()
assert icon[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',icon[16:24])==(64,64)
