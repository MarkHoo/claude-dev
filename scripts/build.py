#!/usr/bin/env python3
"""生成站点的英文阅读模式，并给中文页面补上语言切换入口。

用法：python3 scripts/build.py
依赖：pip install markdown
"""
import hashlib
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://claude-dev-zh.netlify.app'
MD_EN = os.path.join(ROOT, 'md', 'en')
EN_DIR = os.path.join(ROOT, 'en')


def asset_url(name):
    """给静态资源加内容 hash 版本号，避免浏览器继续使用强缓存的旧 CSS/JS。"""
    data = open(os.path.join(ROOT, 'assets', name), 'rb').read()
    return f'/assets/{name}?v=' + hashlib.md5(data).hexdigest()[:10]


CSS_URL = asset_url('style.css')
APP_JS_URL = asset_url('app.js')
TOC_JS_URL = asset_url('toc.js')

CARD_RE = re.compile(
    r'<a class="card" href="/posts/([^/]+)/" data-cat="([^"]+)"'
    r'.*?<span class="tag">([^<]*)</span><span>[^<]*</span><span>([^<]*)</span>'
    r'<span>约 (\d+) 分钟</span>', re.S)

HEAD = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="alternate" hreflang="zh-CN" href="{alt}">
<link rel="stylesheet" href="{css}">
</head>
<body>
<header class="top"><div class="wrap">
<a class="brand" href="/en/">claude<span>.dev</span></a>
<nav class="top-nav">
<a class="lang-switch" href="{alt_path}" hreflang="zh-CN" lang="zh-CN">简体中文</a>
</nav></div></header>
'''

FOOT = '''<footer class="bot"><div class="wrap">
<p>For personal study only. Copyright Anthropic and the original authors.</p>
</div></footer>
'''


def esc(s):
    return html.escape(s, quote=True)


def read_meta():
    """从中文首页读出文章的排序、分类与阅读时长。"""
    page = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    rows = []
    for m in CARD_RE.finditer(page):
        rows.append({'slug': m.group(1), 'cat': m.group(2), 'cat_zh': m.group(3),
                     'date': m.group(4), 'minutes': int(m.group(5))})
    return rows


def load_en(slug):
    text = open(os.path.join(MD_EN, slug + '.md'), encoding='utf-8').read()
    title, sub, author, date, url, body = render.split_doc(text)
    author = re.sub(r'\s*\([^)]*\)\s*$', '', author).strip()
    return title, sub, author, date, url, body


def toc_html(heads):
    items = [f'<li class="lv{lv}"><a href="#{hid}">{htxt}</a></li>'
             for lv, hid, htxt in heads if lv in (2, 3)]
    return ('<div class="toc-panel">\n'
            '<div class="toc-head"><span class="toc-title">Contents</span>'
            '<span class="toc-pct" id="toc-pct">0%</span>'
            '<button class="toc-toggle" type="button" aria-expanded="false" '
            'aria-controls="toc-list" aria-label="Expand contents">'
            '<span class="toc-caret" aria-hidden="true"></span></button></div>\n'
            '<div class="toc-track"><div class="toc-track-fill" id="toc-fill"></div></div>\n'
            '<nav class="toc" id="toc-list"><ul>\n'
            + '\n'.join(items) + '\n</ul></nav>\n</div>')


def post_nav(rows, titles, slug):
    """按首页顺序生成英文的上一篇 / 下一篇标题卡片。"""
    i = next((k for k, r in enumerate(rows) if r['slug'] == slug), -1)

    def card(row, cls, label, arrow, arrow_first):
        if row is None:
            return '<div class="navslot"></div>'
        arrow_html = f'<span class="nav-arrow">{arrow}</span>'
        body = (f'<span class="nav-body">'
                f'<span class="nav-label">{label} · {esc(row["cat"])}</span>'
                f'<span class="nav-title">{esc(titles[row["slug"]])}</span>'
                f'</span>')
        inner = arrow_html + body if arrow_first else body + arrow_html
        return f'<a class="navcard {cls}" href="/en/posts/{row["slug"]}/">{inner}</a>'

    prev = rows[i - 1] if i > 0 else None
    nxt = rows[i + 1] if 0 <= i < len(rows) - 1 else None
    return ('<nav class="postnav" aria-label="Adjacent articles">'
            + card(prev, 'prev', 'Previous', '←', True)
            + card(nxt, 'next', 'Next', '→', False)
            + '</nav>')


def article_page(meta, rows, titles):
    slug = meta['slug']
    title, sub, author, date, url, body = load_en(slug)
    heads = render._headings(body, slug, '/media', '/en/posts')
    content = render.render_body(body, slug, link='/en/posts', clean=True)
    page = HEAD.format(
        title=f'{esc(title)} · claude.dev',
        desc=esc(sub),
        alt=f'{SITE}/posts/{slug}/',
        alt_path=f'/posts/{slug}/',
        css=CSS_URL,
    )
    page += '<div class="wrap reading">\n'
    page += f'<aside class="toc-side">\n{toc_html(heads)}\n</aside>\n'
    page += f'<article class="post">\n<h1>{esc(title)}</h1>\n'
    page += (f'<div class="postmeta"><span class="tag">{esc(meta["cat"])}</span>'
             f'<span>{esc(author)}</span><span>{date}</span>'
             f'<span><a href="{esc(url)}" target="_blank" rel="noopener">View original</a></span></div>\n')
    # 与中文版保持同样的头部信息块，切换语言时版面不跳动
    page += f'<p>{esc(sub)}</p>\n'
    page += (f'<ul>\n<li>Published: {date}</li>\n'
             f'<li>URL: <a href="{esc(url)}" target="_blank" rel="noopener">{esc(url)}</a></li>\n</ul>\n<hr>\n')
    page += content
    page += post_nav(rows, titles, slug)
    page += '\n<p class="backlink"><a href="/en/">← All articles</a></p>\n</article></div>\n'
    page += FOOT + f'<script src="{TOC_JS_URL}"></script>\n</body>\n</html>\n'
    return page


def index_page(rows):
    cards = []
    for r in rows:
        title, sub, author, date, url, _ = load_en(r['slug'])
        data_text = ' '.join([title, sub, author, r['cat']]).lower()
        cards.append(
            f'<a class="card" href="/en/posts/{r["slug"]}/" data-cat="{esc(r["cat"])}" '
            f'data-text="{esc(data_text)}"><div class="t">{esc(title)}</div>'
            f'<div class="d">{esc(sub)}</div><div class="meta"><span class="tag">{esc(r["cat"])}</span>'
            f'<span>{esc(author)}</span><span>{date}</span>'
            f'<span>{r["minutes"]} min read</span></div></a>')
    cats = ['all', 'Playbooks', 'Engineering', 'Agents', 'Tutorials', 'Skills']
    chips = ''.join(
        f'<button class="chip{" on" if c == "all" else ""}" data-cat="{c}">'
        f'{"All" if c == "all" else c}</button>' for c in cats)
    page = HEAD.format(title='claude.dev · Articles', desc='English articles from claude.dev',
                       alt=f'{SITE}/', alt_path='/', css=CSS_URL)
    page += '<div class="wrap">\n<section class="hero">\n'
    page += ('<div class="search"><input id="q" type="search" placeholder="Search title, author, summary…" '
             'autocomplete="off"><span class="count" id="count"></span></div>\n')
    page += f'<div class="chips">{chips}</div>\n</section>\n<div class="grid" id="grid">\n'
    page += '\n'.join(cards) + '\n</div>\n</div>\n'
    page += FOOT + f'<script src="{APP_JS_URL}"></script>\n</body>\n</html>\n'
    return page


SWITCH_EN = '<a class="lang-switch" href="{href}" hreflang="en" lang="en">English</a>'
ALT_EN = '<link rel="alternate" hreflang="en" href="{url}">'


def patch_zh(pages):
    """给中文页面补上「English」切换入口与 hreflang 声明，并清掉指向不存在标题的目录项。

    pages: [(path, en_href, en_url)]
    """
    for path, href, url in pages:
        src = open(path, encoding='utf-8').read()
        if 'class="lang-switch"' not in src:
            link = SWITCH_EN.format(href=href)
            src, n = re.subn(r'(<a href="https://claude\.dev/"[^>]*>[^<]*</a>)(\n</nav>)',
                             lambda m: m.group(1) + '\n' + link + m.group(2), src, count=1)
            if not n:
                print(f'!! 没找到导航栏: {path}', file=sys.stderr)
                continue
        if 'rel="alternate" hreflang="en"' not in src:
            src = src.replace(f'<link rel="stylesheet" href="{CSS_URL}">',
                              ALT_EN.format(url=url) + f'\n<link rel="stylesheet" href="{CSS_URL}">', 1)
        ids = set(re.findall(r'<h[234] id="([^"]+)"', src))
        dead = [a for a in re.findall(r'<li class="lv\d"><a href="#([^"]+)"', src) if a not in ids]
        for a in dead:
            src = re.sub(r'<li class="lv\d"><a href="#%s">[^<]*</a></li>\n' % re.escape(a), '', src)
        open(path, 'w', encoding='utf-8').write(src)


NOT_FOUND = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Page not found · claude.dev</title>
<meta name="description" content="404">
<link rel="alternate" hreflang="zh-CN" href="{site}/404.html">
<link rel="stylesheet" href="{css}">
</head>
<body>
<header class="top"><div class="wrap">
<a class="brand" href="/en/">claude<span>.dev</span></a>
<nav class="top-nav">
<a class="lang-switch" href="/404.html" hreflang="zh-CN" lang="zh-CN">简体中文</a>
</nav></div></header>
<div class="wrap"><h1>404</h1><p class="sub">This page doesn't exist. <a href="/en/">Back to all articles</a></p></div>
<footer class="bot"><div class="wrap">
<p>For personal study only. Copyright Anthropic and the original authors.</p>
</div></footer>
</body>
</html>
"""


def sitemap(rows):
    """在原有中文条目后面追加英文条目，原文件其余内容保持不动。"""
    path = os.path.join(ROOT, 'sitemap.xml')
    src = open(path, encoding='utf-8').read()
    src = re.sub(r'\s*<url><loc>[^<]*/en/(?:posts/[^<]*)?</loc>.*?</url>', '', src)
    extra = [f'  <url><loc>{SITE}/en/posts/{r["slug"]}/</loc><lastmod>{r["date"]}</lastmod></url>'
             for r in rows]
    extra.append(f'  <url><loc>{SITE}/en/</loc><lastmod>{rows[0]["date"]}</lastmod></url>')
    return src.replace('</urlset>', '\n'.join(extra) + '\n</urlset>')


def main():
    rows = read_meta()
    titles = {r['slug']: load_en(r['slug'])[0] for r in rows}
    for r in rows:
        d = os.path.join(EN_DIR, 'posts', r['slug'])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(
            article_page(r, rows, titles))
    os.makedirs(EN_DIR, exist_ok=True)
    open(os.path.join(EN_DIR, 'index.html'), 'w', encoding='utf-8').write(index_page(rows))
    open(os.path.join(EN_DIR, '404.html'), 'w', encoding='utf-8').write(
        NOT_FOUND.format(site=SITE, css=CSS_URL))
    p404 = os.path.join(ROOT, '404.html')
    src = open(p404, encoding='utf-8').read()
    open(p404, 'w', encoding='utf-8').write(
        re.sub(r'/assets/style\.css(?:\?v=[^"]*)?', CSS_URL, src))
    xml = sitemap(rows)
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(xml)

    pages = [(os.path.join(ROOT, 'index.html'), '/en/', f'{SITE}/en/'),
             (os.path.join(ROOT, '404.html'), '/en/', f'{SITE}/en/')]
    for r in rows:
        pages.append((os.path.join(ROOT, 'posts', r['slug'], 'index.html'),
                      f'/en/posts/{r["slug"]}/', f'{SITE}/en/posts/{r["slug"]}/'))
    patch_zh(pages)
    print(f'生成英文页面 {len(rows)} 篇，中文页面已补语言切换入口')


if __name__ == '__main__':
    main()
