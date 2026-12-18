"""把 md/ 下的 Markdown 渲染成站点文章 HTML 片段。"""
import re
import markdown


def slugify(text):
    s = text.strip().lower()
    s = re.sub(r'[^\w\s-]', '', s)
    s = re.sub(r'\s+', '-', s)
    return s


def unescape_md(t):
    """Markdown 源里为防误解析写的反斜杠转义，展示时还原成字面字符。"""
    for ch in '~_[.&<':
        t = t.replace('\\' + ch, ch)
    return t


def split_doc(text):
    """拆成 (标题, 摘要, 作者, 日期, 原文地址, 正文)。"""
    lines = text.split('\n')
    title = lines[0].lstrip('#').strip()
    sub = lines[2].strip() if len(lines) > 2 else ''
    i = 3
    while i < len(lines) and not lines[i].strip():
        i += 1
    author = date = url = ''
    while i < len(lines) and lines[i].startswith('- '):
        label, _, value = lines[i][2:].partition('：')
        if not value:
            label, _, value = lines[i][2:].partition(':')
        label, value = label.strip().lower(), value.strip()
        if label in ('author', '作者'):
            author = value
        elif label in ('published', '发布日期', '发布于'):
            date = value
        elif label in ('url', '网址'):
            url = value.strip('<> ')
        i += 1
    while i < len(lines) and lines[i].strip() in ('', '---'):
        i += 1
    return title, sub, author, date, url, '\n'.join(lines[i:])


def clean_escapes(text):
    r"""还原 Markdown 里为防误解析写的转义（\~ \& \<）；代码块与行内代码保持原样。"""
    out, fence = [], None
    for line in text.split('\n'):
        if re.match(r'^\s*(```+|~~~+)', line):
            fence = None if fence else line.strip()[:3]
            out.append(line)
            continue
        if fence:
            out.append(line)
            continue
        parts = line.split('`')
        for i in range(0, len(parts), 2):
            seg = parts[i]
            seg = seg.replace('\\~', '~').replace('\\&', '&').replace('\\<', '&lt;')
            parts[i] = seg
        out.append('`'.join(parts))
    return '\n'.join(out)


def localize(s, slug, media, link):
    """把原站媒体与文章链接改写到本站本地路径。"""
    s = re.sub(r'\(https?://claude\.dev/media/([0-9a-f]{16,}\.[a-z0-9]+)\)',
               lambda m: f'({media}/{slug}/{m.group(1)})', s)
    s = s.replace('](../media/', f']({media}/')
    s = s.replace('](https://claude.dev/media/', f']({media}/{slug}/')
    s = re.sub(r'\(https?://claude\.dev/blog/([a-z0-9-]+)/?(#[^)\s]*)?\)',
               lambda m: f'({link}/{m.group(1)}/{m.group(2) or ""})', s)
    s = re.sub(r'\(\.\./posts/([a-z0-9-]+)/?(#[^)\s]*)?\)',
               lambda m: f'({link}/{m.group(1)}/{m.group(2) or ""})', s)
    return s


def _inline_html(text):
    """行内 Markdown → HTML（用于标题）。前置占位字符，避免 "1. xxx" 被当成有序列表。"""
    md = markdown.Markdown(extensions=['extra'])
    html = md.convert('@@' + text).strip()
    html = re.sub(r'^<p>@@|</p>$', '', html)
    return re.sub(r'<a href="(https?://[^"]+)">',
                  lambda m: f'<a href="{m.group(1)}" target="_blank" rel="noopener">', html)


def _plain(text):
    """行内 Markdown → 纯文本（用于生成锚点 id）。"""
    t = re.sub(r'`([^`]*)`', r'\1', text)
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t)
    t = re.sub(r'[*_]{1,2}([^*_]+)[*_]{1,2}', r'\1', t)
    return unescape_md(t)


# 只有不带括号说明的 Video:/视频： 段落才渲染成内嵌播放器
VIDEO_FIG = re.compile(r'^\[(?:Video:|视频：)\s?(.*?)\]\((\S+?\.mp4)\)(?:[ \t]*(?:——|—)[ \t]*(.*))?$')


def _headings(body, slug, media, link):
    """按出现顺序返回 [(level, id, html)]，锚点沿用原站英文 id。"""
    out, fence = [], None
    for line in body.split('\n'):
        m = re.match(r'^\s*(```+|~~~+)', line)
        if m:
            fence = None if fence else m.group(1)
            continue
        if fence:
            continue
        m = re.match(r'^(#{2,4})\s+(.*?)\s*$', line)
        if not m:
            continue
        raw = re.sub(r'\s*\{#[^}]*\}$', '', m.group(2))
        out.append((len(m.group(1)), slugify(_plain(raw)), _inline_html(localize(raw, slug, media, link))))
    return out


def render_body(body, slug, *, media='/media', link='/posts', clean=False):
    if clean:
        body = clean_escapes(body)
    figs, lines = [], []
    for line in body.split('\n'):
        m = VIDEO_FIG.match(line)
        if not m:
            lines.append(localize(line, slug, media, link))
            continue
        cap, src, tail = m.group(1), m.group(2), (m.group(3) or '').strip()
        src = re.sub(r'^https?://claude\.dev/media/', f'{media}/{slug}/', src)
        src = src.replace('../media/', f'{media}/')
        figs.append((src, cap + (' —— ' + tail if tail else '')))
        lines.append(f'@@FIG{len(figs) - 1}@@')

    heads = _headings(body, slug, media, link)
    html = markdown.Markdown(extensions=['extra', 'sane_lists']).convert('\n'.join(lines))

    def fig(m):
        src, cap = figs[int(m.group(1))]
        return ('<figure class="video-fig"><video controls preload="metadata" playsinline '
                f'src="{src}"></video><figcaption>{cap}</figcaption></figure>')
    html = re.sub(r'<p>@@FIG(\d+)@@</p>', fig, html)
    html = re.sub(r'@@FIG(\d+)@@', fig, html)

    # 给标题补 id：按出现顺序与源文件标题一一对应
    seq = iter(heads)

    def add_id(m):
        level, inner = m.group(1), m.group(2)
        try:
            h = next(seq)
            return f'<h{level} id="{h[1]}">{inner}</h{level}>'
        except StopIteration:
            plain = re.sub(r'<[^>]+>', '', inner)
            return f'<h{level} id="{slugify(plain)}">{inner}</h{level}>'
    html = re.sub(r'<h([234])>(.*?)</h\1>', add_id, html)

    html = re.sub(r'<a href="(https?://[^"]+)">',
                  lambda m: f'<a href="{m.group(1)}" target="_blank" rel="noopener">', html)
    html = html.replace(' />', '>')
    return html
