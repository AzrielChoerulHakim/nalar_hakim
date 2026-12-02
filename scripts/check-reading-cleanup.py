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
    if p == ROOT/'index.html':
        assert 'nature-pause' not in html, p
        assert html.count('data-theme-toggle hidden') == 1, p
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

# Art is landing-scoped, static, and in the original scale's coordinate space.
from xml.etree import ElementTree
for variant in ('day','night'):
    art=ROOT/f'preview/art/dualisme-{variant}.svg'
    root=ElementTree.parse(art).getroot()
    assert root.attrib.get('viewBox')=='0 0 560 500', art
    assert not any(node.tag.endswith('script') for node in root.iter()), art
    assert f'dualisme-{variant}.svg' in (ROOT/'preview/landing-cover.css').read_text(), art
print('PASS: original-scale diptych, no executable artwork')
