"""Dependency-free static build. Only explicit public assets enter dist/."""
import json
import shutil
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist'
COPY = json.loads((ROOT / 'content/copy.json').read_text())
METRICS = json.loads((ROOT / 'content/metrics.json').read_text())

def icon(i):
    shapes = ['<circle cx="12" cy="12" r="7"/><path d="M12 2v20M2 12h20"/>', '<path d="M4 18V9m8 9V4m8 14v-6M2 21h20"/>', '<path d="m12 2 9 5v10l-9 5-9-5V7Zm-9 5 9 5 9-5m-9 5v10"/>', '<path d="M5 3h10l4 4v14H5Zm4 6h4m-4 4h6m-6 4h6"/>', '<circle cx="12" cy="12" r="3"/><path d="m12 2 2 5 5-2-2 5 5 2-5 2 2 5-5-2-2 5-2-5-5 2 2-5-5-2 5-2-2-5 5 2Z"/>', '<circle cx="12" cy="5" r="3"/><circle cx="5" cy="18" r="3"/><circle cx="19" cy="18" r="3"/><path d="m10 8-4 7m8-7 4 7M8 18h8"/>']
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.25" aria-hidden="true">'+shapes[i]+'</svg>'

def build(lang, research=False):
    c = COPY[lang]
    base = '/' if lang == 'en' else '/zh/'
    path = base + ('research/' if research else '')
    alt = ('/zh/' if lang == 'en' else '/') + ('research/' if research else '')
    nav = ''.join(f'<a href="{base}#{key}">{label}</a>' for key, label in zip(['model','benchmarks','possibilities','about'],c['nav']))
    header = f'''<a class="skip-link" href="#main">{'Skip to content' if lang=='en' else '跳至正文'}</a>
    <header class="site-header"><a class="brand" href="{base}" aria-label="MeThere home">MeThere<span class="brand-cn">镜留</span></a>
    <nav class="desktop-nav" aria-label="{'Main navigation' if lang=='en' else '主导航'}">{nav}</nav>
    <div class="header-actions"><a class="language" href="{alt}" lang="{'zh-CN' if lang=='en' else 'en'}">{'中文' if lang=='en' else 'EN'}</a><a class="button small header-contact" href="mailto:support@me-there.com">{c['contact']}</a><button class="menu-toggle" aria-expanded="false" aria-controls="mobile-nav" aria-label="{c['menu']}" data-open-label="{c['menu']}" data-close-label="{c['closeMenu']}"><span></span><span></span></button></div>
    <nav id="mobile-nav" class="mobile-nav" hidden>{nav}<a href="mailto:support@me-there.com">{c['contact']}</a></nav></header>'''
    footer = f'''<footer class="footer wrap"><div><a class="brand" href="{base}">MeThere<span class="brand-cn">镜留</span></a><p>{c['footerLine']}</p></div><div class="footer-right"><a href="mailto:support@me-there.com">support@me-there.com</a><span>{c['footerNote']}</span><span>© 2026 MeThere</span></div></footer>'''
    metric_cards = ''
    for m in METRICS:
        metric_cards += f'''<article class="metric-card"><div class="metric-top"><h3>{m['dataset']}</h3><span>{('HUMAN BEHAVIOR' if m['id']=='cross-psych' else 'SYNTHETIC PREFERENCES') if lang=='en' else ('真人行为预测' if m['id']=='cross-psych' else '合成稳定偏好')}</span></div>
        <div class="metric-number">{m['value']}<span>%</span></div><p class="metric-label">{m['label'][lang]}</p><p class="metric-highlight">{m['highlight'][lang]}</p>
        <div class="comparison"><div class="bar-label"><span>{"MeThere Flash" if m["id"]=="cross-psych" else "MeThere"}</span><b>{m['value']}%</b></div><div class="bar"><i style="--value:{m['value']}%"></i></div><div class="bar-label secondary"><span>{m['comparison']['label'][lang]}</span><b>{m['comparison']['value']}%</b></div><div class="bar secondary"><i style="--value:{m['comparison']['value']}%"></i></div></div>
        <p class="metric-sample">{m['sample'][lang]}</p><a class="text-link" href="{base}research/#{m['id']}">{c['readResearch']}</a></article>'''
    if research:
        details = ''
        for m in METRICS:
            details += f'''<article class="research-detail" id="{m['id']}"><div><p class="eyebrow">{m['dataset']}</p><h2>{m['value']}<em>%</em></h2><p>{m['label'][lang]}</p></div><div><dl><dt>{c['modelName']}</dt><dd>{escape(m['model'])}</dd><dt>{c['protocolLabel']}</dt><dd>{m['protocol'][lang]}<br>{m['sample'][lang]}</dd><dt>{c['comparisonLabel']}</dt><dd>{m['comparison']['label'][lang]}: {m['comparison']['value']}%<br>{m['highlight'][lang]}</dd><dt>{c['date']}</dt><dd>{m['date']}</dd></dl><h3>{c['limitsLabel']}</h3><p>{m['limitations'][lang]}</p></div></article>'''
        main = f'''<main id="main" class="wrap research-page"><a class="text-link" href="{base}">{c['back']}</a><p class="eyebrow">{c['researchNote']}</p><h1>{c['researchTitle']}</h1><p class="lead">{c['researchIntro']}</p><p class="research-summary">{c['researchSummary']}</p>{details}<a class="button" href="mailto:support@me-there.com?subject=Research%20collaboration">{c['researchContact']}</a></main>'''
    else:
        features = ''.join(f'<div class="feature"><span class="feature-dot" aria-hidden="true"></span><div><h3>{title}</h3><p>{body}</p></div></div>' for title,body in c['features'])
        profiles = ''.join(f'<button class="profile {"active" if i==0 else ""}" data-profile="{i}" aria-pressed="{"true" if i==0 else "false"}">{label}</button>' for i,label in enumerate(c['profiles']))
        options = ''.join(f'<div class="response-row"><div><span>{label}</span><b data-probability="{i}">{[64,24,12][i]}%</b></div><div class="response-track"><i data-response="{i}" style="--value:{[64,24,12][i]}%"></i></div></div>' for i,label in enumerate(c['demoOptions']))
        apps = ''.join(f'<article class="application">{icon(i)}<h3>{title}</h3><p>{body}</p></article>' for i,(title,body) in enumerate(c['applications']))
        main = f'''<main id="main">
        <section class="hero wrap" aria-labelledby="hero-title"><div class="hero-copy"><p class="eyebrow"><span class="mini-spark" aria-hidden="true">✳</span> {c['eyebrow']}</p><h1 id="hero-title">{c['hero']}</h1><p class="hero-intro">{c['intro']}</p><div class="hero-actions"><a class="button" href="#model">{c['explore']}</a><a class="text-link" href="#benchmarks">{c['results']}</a></div></div>
        <div class="field-art"><div class="field-glow"></div><div class="sphere-fallback"></div><canvas id="field-canvas" aria-hidden="true"></canvas><div class="field-caption"><span>{c['sphereLabel']}</span><p>{c['sphereCaption']}</p><small>{c['illustrative']}</small></div><span class="orb-label orb-label-one">{"PREFERENCE" if lang=="en" else "偏好"}</span><span class="orb-label orb-label-two">{"CONTEXT" if lang=="en" else "情境"}</span><span class="orb-label orb-label-three">{"DECISION" if lang=="en" else "决策"}</span></div>
        <div class="hero-bottom"><span>{c['heroFoot']}</span><span class="hero-coordinate">IRF / MeThere</span></div></section>
        <section id="benchmarks" class="proof section wrap"><div class="section-heading"><div><p class="eyebrow">{c['proofLabel']}</p><h2>{c['proofTitle']}</h2></div><p class="section-intro">{c['proofIntro']}</p></div><div class="metrics-grid">{metric_cards}</div><p class="section-meta">{c['internal']}</p></section>
        <section id="model" class="model-section section"><div class="wrap model-grid"><div><p class="eyebrow">{c['modelLabel']}</p><h2>{c['modelTitle']}</h2><p class="model-intro">{c['modelIntro']}</p><p class="model-family">MeThere Light <span>/</span> Flash <span>/</span> Pro</p><div class="features">{features}</div></div><div class="demo"><div class="demo-top"><span class="demo-symbol" aria-hidden="true">✳</span><span>{c['demoLabel']}</span></div><h3>{c['demoQuestion']}</h3><div class="profile-switch" role="group" aria-label="{'Illustrative individual' if lang=='en' else '示意个体'}">{profiles}</div><div class="responses" aria-live="polite" aria-atomic="true">{options}</div><p class="demo-note">{c['demoNote']}</p></div><p class="model-complement">{c['modelComplement']}</p></div></section>
        <section id="possibilities" class="section applications-section wrap"><div class="section-heading"><div><p class="eyebrow">{c['applicationsLabel']}</p><h2>{c['applicationsTitle']}</h2></div><p class="section-intro">{c['applicationsIntro']}</p></div><div class="applications">{apps}</div><p class="section-meta">{c['researchDirections']}</p></section>
        <section id="app" class="mirror-section wrap"><div class="mirror-art" role="img" aria-label="{c['mirrorIntro']}"><div class="planet-path"></div><div class="planet planet-past"></div><span class="chapter chapter-past">{c['chapterPast']}</span><div class="planet planet-now"></div><span class="chapter chapter-now">{c['chapterNow']}</span><div class="planet planet-next"></div><span class="chapter chapter-next">{c['chapterNext']}</span><div class="star star-a">+</div><div class="star star-b">+</div><div class="star star-c">+</div></div><div class="mirror-copy"><p class="eyebrow">{c['mirrorLabel']}</p><h2>{c['mirrorTitle']}</h2><p class="mirror-intro">{c['mirrorIntro']}</p><p>{c['mirrorBody']}</p><a class="text-link" href="mailto:support@me-there.com?subject=MeThere%20product%20updates">{c['mirrorAction']}</a><small>{c['mirrorState']}</small></div></section>
        <section id="about" class="about-section section wrap"><p class="eyebrow">{c['aboutLabel']}</p><div><h2>{c['aboutTitle']}</h2><p>{c['aboutText']}</p></div></section>
        <section id="contact" class="contact-section"><div class="wrap"><p class="eyebrow">{c['ctaLabel']}</p><h2>{c['ctaTitle']}</h2><p>{c['ctaText']}</p><a class="button" href="mailto:support@me-there.com">{c['email']}</a><a class="contact-email" href="mailto:support@me-there.com">support@me-there.com</a></div></section></main>'''
    title = ('Research — MeThere' if lang=='en' else '研究成果 — MeThere 镜留') if research else c['title']
    return f'''<!doctype html><html lang="{c['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><meta name="description" content="{c['description']}"><meta name="theme-color" content="#2E1B47"><link rel="canonical" href="https://me-there.com{path}"><link rel="alternate" hreflang="en" href="https://me-there.com/{'research/' if research else ''}"><link rel="alternate" hreflang="zh-CN" href="https://me-there.com/zh/{'research/' if research else ''}"><meta property="og:title" content="{title}"><meta property="og:description" content="{c['description']}"><meta property="og:type" content="website"><meta property="og:url" content="https://me-there.com{path}"><meta property="og:image" content="https://me-there.com/assets/social-card.png"><meta property="og:locale" content="{'en_US' if lang=='en' else 'zh_CN'}"><link rel="icon" href="data:,"><link rel="stylesheet" href="/assets/style.css"><script src="/assets/app.js" defer></script></head><body>{header}{main}{footer}</body></html>'''

def main():
    OUT.mkdir(exist_ok=True)
    shutil.copytree(ROOT / 'assets', OUT / 'assets', dirs_exist_ok=True)
    for lang in COPY:
        for research in (False, True):
            directory = OUT / ('zh' if lang=='zh' else '') / ('research' if research else '')
            directory.mkdir(parents=True, exist_ok=True)
            (directory/'index.html').write_text(build(lang, research))
    (OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://me-there.com/sitemap.xml\n')
    urls = ['', 'zh/', 'research/', 'zh/research/']
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://me-there.com/{p}</loc></url>' for p in urls)+'</urlset>')
    (OUT/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found — MeThere</title><link rel="stylesheet" href="/assets/style.css"><main class="wrap research-page"><p class="eyebrow">404</p><h1>A different<br><em>direction.</em></h1><p>This page could not be found.</p><a class="button" href="/">Back to MeThere</a></main></html>')
    print('Built 4 pages in dist/ (English + Chinese).')

if __name__ == '__main__':
    main()
