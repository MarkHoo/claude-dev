#!/usr/bin/env python3
"""从 md/*.md 生成中文文章页与首页。

中文标题使用显式的 {#english-anchor}，因此目录与正文 id 都与英文原站一致。

用法：python3 scripts/build_zh.py
依赖：pip install markdown
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402
import render  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://claude-dev-zh.netlify.app'
MD = os.path.join(ROOT, 'md')
POSTS = os.path.join(ROOT, 'posts')

HEAD = '''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="alternate" hreflang="en" href="{alt}">
<link rel="stylesheet" href="/assets/style.css">
</head>
<body>
<header class="top"><div class="wrap">
<a class="brand" href="/">claude<span>.dev</span> 中文</a>
<nav class="top-nav">
<a href="/">全部文章</a>
<a href="https://claude.dev/" target="_blank" rel="noopener">原站</a>
<a class="lang-switch" href="{alt_path}" hreflang="en" lang="en">English</a>
</nav></div></header>
'''

FOOT = '''<footer class="bot"><div class="wrap">
<p>本站为简体中文人工重译版，仅供个人学习阅读。版权归 Anthropic 及原作者所有。</p>
</div></footer>
'''

HEADING_RE = re.compile(r'^(#{2,4})\s+(.*?)\s*$')
ANCHOR_RE = re.compile(r'\s*\{#([^}]+)\}\s*$')


def esc(s):
    return html.escape(s, quote=True)


def read_meta():
    """沿用首页现有的排序、分类与阅读时长。"""
    return build.read_meta()


def load_zh(slug):
    path = os.path.join(MD, slug + '.md')
    text = open(path, encoding='utf-8').read()
    title, sub, author, date, url, body = render.split_doc(text)
    author = re.sub(r'\s*[（(][^）)]*[）)]\s*$', '', author).strip()
    return title, sub, author, date, url, body


def parse_headings(body, slug):
    """返回 [(级别, 显式英文锚点, 标题 HTML)]。"""
    out, fence = [], None
    for line in body.split('\n'):
        m = re.match(r'^\s*(```+|~~~+)', line)
        if m:
            fence = None if fence else m.group(1)
            continue
        if fence:
            continue
        m = HEADING_RE.match(line)
        if not m:
            continue
        raw = m.group(2)
        a = ANCHOR_RE.search(raw)
        if a:
            anchor = a.group(1)
            raw = raw[:a.start()].rstrip()
        else:
            anchor = render.slugify(render._plain(raw))
        out.append((len(m.group(1)), anchor,
                    render._inline_html(render.localize(raw, slug, '/media', '/posts'))))
    return out


def toc_html(heads):
    items = [f'<li class="lv{lv}"><a href="#{hid}">{htxt}</a></li>'
             for lv, hid, htxt in heads if lv in (2, 3)]
    return '<nav class="toc"><div class="toc-h">目录</div><ul>\n' + '\n'.join(items) + '\n</ul></nav>'


def render_zh(body, slug, heads):
    """渲染正文，并把渲染器生成的中文 id 依次替换为显式英文锚点。"""
    clean = re.sub(r'\s*\{#[^}]+\}\s*$', '', body, flags=re.M)
    content = render.render_body(clean, slug, media='/media', link='/posts', clean=True)
    ids = iter([h[1] for h in heads])

    def add_id(m):
        level, inner = m.group(1), m.group(2)
        try:
            hid = next(ids)
        except StopIteration:
            hid = render.slugify(re.sub(r'<[^>]+>', '', inner))
        return f'<h{level} id="{hid}">{inner}</h{level}>'

    return re.sub(r'<h([234]) id="[^"]*">(.*?)</h\1>', add_id, content)


def article_page(meta):
    slug = meta['slug']
    title, sub, author, date, url, body = load_zh(slug)
    heads = parse_headings(body, slug)
    content = render_zh(body, slug, heads)
    page = HEAD.format(
        title=f'{esc(title)} · claude.dev 中文',
        desc=esc(sub),
        alt=f'{SITE}/en/posts/{slug}/',
        alt_path=f'/en/posts/{slug}/',
    )
    page += f'<div class="wrap"><article class="post">\n<h1>{esc(title)}</h1>\n'
    page += (f'<div class="postmeta"><span class="tag">{esc(meta["cat_zh"])}</span>'
             f'<span>{esc(author)}</span><span>{date}</span>'
             f'<span><a href="{esc(url)}" target="_blank" rel="noopener">查看原文</a></span></div>\n')
    page += toc_html(heads) + '\n'
    page += f'<p>{esc(sub)}</p>\n'
    page += (f'<ul>\n<li>发布于：{date}</li>\n'
             f'<li>原文地址：<a href="{esc(url)}" target="_blank" rel="noopener">{esc(url)}</a></li>\n</ul>\n<hr>\n')
    page += content
    page += '\n<p class="backlink"><a href="/">← 全部文章</a></p>\n</article></div>\n'
    page += FOOT + '</body>\n</html>\n'
    return page


def index_page(rows):
    cards = []
    for r in rows:
        title, sub, author, date, url, _ = load_zh(r['slug'])
        data_text = ' '.join([title, sub, author, r['cat_zh']]).lower()
        cards.append(
            f'<a class="card" href="/posts/{r["slug"]}/" data-cat="{esc(r["cat"])}" '
            f'data-text="{esc(data_text)}"><div class="t">{esc(title)}</div>'
            f'<div class="d">{esc(sub)}</div><div class="meta"><span class="tag">{esc(r["cat_zh"])}</span>'
            f'<span>{esc(author)}</span><span>{date}</span>'
            f'<span>约 {r["minutes"]} 分钟</span></div></a>')
    cats = ['all', 'Playbooks', 'Engineering', 'Agents', 'Tutorials', 'Skills']
    zh = {'all': '全部', 'Playbooks': '实战手册', 'Engineering': '工程实践',
          'Agents': '智能体', 'Tutorials': '教程', 'Skills': '技能'}
    chips = ''.join(
        f'<button class="chip{" on" if c == "all" else ""}" data-cat="{c}">'
        f'{zh[c]}</button>' for c in cats)
    page = HEAD.format(title='claude.dev 中文 · 文章合集',
                       desc='claude.dev 全部文章的中文翻译',
                       alt=f'{SITE}/en/', alt_path='/en/')
    page += '<div class="wrap">\n<section class="hero">\n<h1>claude.dev 中文文章合集</h1>\n'
    page += (f'<p class="sub">来自 <a href="https://claude.dev/" target="_blank" '
             f'rel="noopener">claude.dev</a> 的全部文章，含原文配图与视频，共 {len(rows)} 篇。'
             f'按 <kbd>/</kbd> 快速搜索。</p>\n')
    page += ('<div class="search"><input id="q" type="search" placeholder="搜索标题、作者、摘要…" '
             'autocomplete="off"><span class="count" id="count"></span></div>\n')
    page += f'<div class="chips">{chips}</div>\n</section>\n<div class="grid" id="grid">\n'
    page += '\n'.join(cards) + '\n</div>\n</div>\n'
    page += FOOT + '<script src="/assets/app.js"></script>\n</body>\n</html>\n'
    return page


def main():
    rows = read_meta()
    for r in rows:
        d = os.path.join(POSTS, r['slug'])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(article_page(r))
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(index_page(rows))
    print(f'生成中文页面 {len(rows)} 篇，并重建首页')


if __name__ == '__main__':
    main()
