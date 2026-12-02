"""Check generated pages, all local links, metric text, and public artifact boundaries."""
from html.parser import HTMLParser
from pathlib import Path
import json
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
class Document(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids, self.links, self.h1 = set(), [], 0
        self.feed(html)
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            assert attrs['id'] not in self.ids, f'Duplicate ID: {attrs["id"]}'
            self.ids.add(attrs['id'])
        if tag == 'h1': self.h1 += 1
        for key in ('href', 'src'):
            if key in attrs: self.links.append(attrs[key])

pages = {p: Document(p.read_text()) for p in DIST.rglob('*.html')}
count = 0
for path, doc in pages.items():
    assert doc.h1 == 1, f'Expected one H1: {path}'
    for link in doc.links:
        parsed = urlsplit(link)
        if parsed.scheme or parsed.netloc: continue
        target = (DIST / unquote(parsed.path).lstrip('/')) if parsed.path.startswith('/') else path.parent / unquote(parsed.path)
        if not parsed.path: target = path
        if target.is_dir(): target = target / 'index.html'
        assert target.exists(), f'Broken link in {path}: {link}'
        if parsed.fragment: assert parsed.fragment in pages[target].ids, f'Missing anchor: {link}'
        count += 1
for metric in json.loads((ROOT/'content/metrics.json').read_text()):
    assert metric['sourceUrl'] is None or metric['sourceUrl'].startswith('https://')
    for path in (DIST/'index.html', DIST/'zh/index.html'):
        assert str(metric['value']) in path.read_text()
        assert metric['dataset'] in path.read_text()
for path in DIST.rglob('*'):
    if path.is_file():
        assert path.suffix in {'.html','.css','.js','.svg','.png','.txt','.xml'}, f'Unexpected public file: {path}'
        if path.suffix not in {'.png'}:
            content = path.read_text()
            for forbidden in ('MeThere_Website_Codex_Brief', '/Users/hjc', '309,257', '600,000,000', '正反差分', '奇对称'):
                assert forbidden not in content, f'Internal content found: {path}'
assert (DIST/'assets/social-card.png').exists(), 'Missing Open Graph image'
print(f'PASS: {len(pages)} HTML pages, {count} local links, metrics, and public artifact allowlist.')
