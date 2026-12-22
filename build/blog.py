#!/usr/bin/env python3
"""Long-form blog + Markdown export.

Generated from the HTML pages `build.py` just wrote, so a future edit to the
section modules, API tables or diagrams shows up in both the interactive site
and the blog. Called from `build.main` after the interactive pages exist.

Outputs:
  {PI_OUT}/blog/                 on-site long articles + index
  {PI_OUT}/blog/md/              the same Markdown the repo copy holds
  <repo>/blog/                   Markdown + standalone SVGs for GitHub
"""
import html as html_lib
import posixpath
import re
import shutil
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
BLOG = REPO / 'blog'

# slug -> deep-dive module attribute on the build module. Must match pkgmeta.PKGS.
DEEP = {
    'agent-core': 'deep_agent',
    'pi-ai': 'deep_ai',
    'coding-agent': 'deep_ca',
    'tui': 'deep_tui',
    'mcp': 'deep_mcp',
    'codemode': 'deep_cm',
    'schema': 'deep_schema',
    'telemetry': 'deep_telemetry',
    'chord': 'deep_chord',
    'durable': 'deep_durable',
    'env': 'deep_env',
    'evals': 'deep_evals',
    'p4': 'deep_p4',
}

VOID = {'br', 'img', 'hr', 'wbr', 'meta', 'link', 'input'}
INLINE = {'span', 'a', 'b', 'strong', 'em', 'code', 'small', 'i', 'br', 'abbr', 'kbd', 'sub', 'sup', 'mark'}
SKIP_TAGS = {'script', 'style', 'button', 'svg', 'svg-slot'}
BLOCK = {'p', 'div', 'section', 'ul', 'ol', 'table', 'figure', 'h1', 'h2', 'h3', 'h4', 'h5', 'blockquote', 'pre', 'header'}


class N:
    def __init__(self, tag, attrs):
        self.tag = tag
        self.attrs = {}
        for k, v in attrs:
            self.attrs[k] = '' if v is None else v
        self.cls = set((self.attrs.get('class') or '').split())
        self.children = []


class Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = N('div', [])
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = N(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                self.stack = self.stack[:i]
                return

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(N(tag, attrs))

    def handle_data(self, data):
        if data:
            self.stack[-1].children.append(data)

    def handle_comment(self, data):
        return


def kids(node):
    return [c for c in node.children if isinstance(c, N)]


def lang_of(node):
    if 'zh' in node.cls and 'en' not in node.cls:
        return 'zh'
    if 'en' in node.cls and 'zh' not in node.cls:
        return 'en'
    return None


def hidden(node, lang):
    got = lang_of(node)
    return got is not None and got != lang


def has_block(node):
    if node.tag in BLOCK:
        return True
    return any(has_block(c) for c in kids(node))


def only_inline(node, lang):
    for c in node.children:
        if isinstance(c, str) or hidden(c, lang) or c.tag in SKIP_TAGS:
            continue
        if c.tag not in INLINE or has_block(c):
            return False
    return True


def find_svg(html, start):
    j = html.find('<svg', start)
    if j < 0:
        return -1, -1
    k = html.find('</svg>', j)
    if k < 0:
        raise SystemExit('blog: unclosed <svg>')
    return j, k + len('</svg>')


def map_outside_svg(html, fn):
    out, i = [], 0
    while True:
        j, end = find_svg(html, i)
        if j < 0:
            out.append(fn(html[i:]))
            break
        out.append(fn(html[i:j]))
        out.append(html[j:end])
        i = end
    return ''.join(out)


def strip_svg(html):
    out, i = [], 0
    while True:
        j, end = find_svg(html, i)
        if j < 0:
            out.append(html[i:])
            break
        out.append(html[i:j])
        i = end
    return ''.join(out)


def _class_add(tag, new_cls):
    """`<foo ...>` -> `<foo ... class="new ...">` (merges an existing class)."""
    name, attrs = tag[1:-1].split(None, 1) if ' ' in tag[1:-1] else (tag[1:-1], '')
    attrs = re.sub(r'\s+open(?=[\s>]|$)', '', ' ' + attrs).rstrip()
    if 'class="' in attrs:
        attrs = attrs.replace('class="', f'class="{new_cls} ', 1)
    else:
        attrs += f' class="{new_cls}"'
    return f'<{name}{attrs}>'


def expand_fragment(fragment):
    """Turn <details>/<summary> into always-visible blocks. No nested details in this site."""
    out, pos = [], 0
    for m in re.finditer(r'</?details\b[^>]*>|</?summary\b[^>]*>', fragment):
        out.append(fragment[pos:m.start()])
        tag = m.group(0)
        if tag.startswith('</details'):
            out.append('</div>')
        elif tag.startswith('</summary'):
            out.append('</h3>')
        elif tag.startswith('<details'):
            out.append(_class_add(tag.replace('<details', '<div', 1), 'expanded'))
        else:
            out.append(_class_add(tag.replace('<summary', '<h3', 1), 'expanded-h'))
        pos = m.end()
    out.append(fragment[pos:])
    return ''.join(out)


def expand_details(html):
    return map_outside_svg(html, expand_fragment)


def site_path(src_rel, url):
    """Resolve a link against the page that contained it. None = leave untouched."""
    if not url or url.startswith(('#', 'mailto:', 'data:', 'javascript:', 'http://', 'https://', '//')):
        return None
    parts = urlsplit(url)
    if not parts.path:
        return None
    joined = posixpath.normpath(posixpath.join(posixpath.dirname(src_rel), unquote(parts.path)))
    if joined.startswith('../') or joined == '..':
        raise SystemExit(f'blog: link escapes the site from {src_rel}: {url}')
    return joined, parts.fragment


def html_href(src_rel, dst_rel, url, article_map):
    got = site_path(src_rel, html_lib.unescape(url))
    if got is None:
        return None
    path, frag = got
    target = article_map.get(path, path)
    rel = posixpath.relpath(target, posixpath.dirname(dst_rel) or '.')
    if frag:
        rel += '#' + frag
    return rel


def rewrite_links(html, src_rel, dst_rel, article_map):
    def sub(fragment):
        def one(m):
            attr, quote, url = m.group(1), m.group(2), m.group(3)
            new = html_href(src_rel, dst_rel, url, article_map)
            if new is None:
                return m.group(0)
            return f'{attr}={quote}{html_lib.escape(new, quote=False)}{quote}'
        return re.sub(r'\b(href|src)=("|\')([^"\']*)\2', one, fragment)
    return map_outside_svg(html, sub)


def live_join(live, path):
    return live + path


def md_href(src_rel, url, article_map, live):
    if not url or url.startswith(('#', 'mailto:', 'data:', 'http://', 'https://', '//')):
        return url or ''
    got = site_path(src_rel, url)
    if got is None:
        return url
    path, frag = got
    target = article_map.get(path)
    if target and target.endswith('/index.html'):
        base = live_join(live, target[:-len('index.html')])
    elif target:
        base = live_join(live, target)
    else:
        base = live_join(live, path)
    if frag:
        base += '#' + frag
    return base


def parse_fragment(fragment):
    builder = Builder()
    builder.feed('<div class="md-root">' + strip_svg(fragment) + '</div>')
    builder.close()
    return builder.root


def squash(text):
    text = text.replace('\u00a0', ' ')
    text = re.sub(r'[ \t]*\n[ \t]*', ' ', text)
    text = re.sub(r'[ \t]{2,}', ' ', text)
    return text.strip()


def code_md(text):
    text = squash(text)
    if '`' in text:
        return '`` ' + text + ' ``'
    return '`' + text + '`'


class Md:
    def __init__(self, lang, src_rel, article_map, live, img_prefix):
        self.lang = lang
        self.src_rel = src_rel
        self.article_map = article_map
        self.live = live
        self.img_prefix = img_prefix

    def inline(self, node):
        parts, prev_elem = [], False
        for c in node.children:
            if isinstance(c, str):
                parts.append(c)
                prev_elem = False
                continue
            if hidden(c, self.lang) or c.tag in SKIP_TAGS or 'anchor' in c.cls or 'swipe-hint' in c.cls:
                continue
            piece = self.inline_node(c)
            if not piece:
                continue
            if prev_elem and parts and not parts[-1][-1:].isspace() and not piece[:1].isspace():
                parts.append(' ')
            parts.append(piece)
            prev_elem = True
        return squash(''.join(parts))

    def inline_node(self, node):
        if hidden(node, self.lang) or node.tag in SKIP_TAGS or 'anchor' in node.cls:
            return ''
        if node.tag == 'code':
            return code_md(self.inline(node) if kids(node) else ''.join(c for c in node.children if isinstance(c, str)))
        if node.tag in ('strong', 'b'):
            inner = self.inline(node)
            return f'**{inner}**' if inner else ''
        if node.tag in ('em', 'i'):
            inner = self.inline(node)
            return f'*{inner}*' if inner else ''
        if node.tag == 'br':
            return ' '
        if node.tag == 'a':
            label = self.inline(node)
            href = md_href(self.src_rel, node.attrs.get('href', ''), self.article_map, self.live)
            if not label:
                return ''
            label = label.replace('[', '(').replace(']', ')')
            return f'[{label}]({href})' if href else label
        return self.inline(node)

    def heading(self, node):
        text = self.inline(node)
        text = re.sub(r'\s+#\s*$', '', text).strip()
        if not text:
            return ''
        return '#' * int(node.tag[1]) + ' ' + text

    def takeaway(self, node):
        label, rest = '', []
        for c in node.children:
            if isinstance(c, N) and 'tl' in c.cls:
                label = self.inline(c)
            elif isinstance(c, str):
                rest.append(c)
            elif not hidden(c, self.lang):
                rest.append(self.inline_node(c))
        body = squash(''.join(rest))
        if label and body:
            return f'> **{label}** {body}'
        if body:
            return f'> {body}'
        return ''

    def kv(self, node, item_cls):
        rows = []
        for item in kids(node):
            if item_cls not in item.cls:
                continue
            n = next((c for c in kids(item) if 'n' in c.cls), None)
            k = next((c for c in kids(item) if 'k' in c.cls), None)
            rows.append((self.inline(k) if k else '', self.inline(n) if n else ''))
        if not rows:
            return ''
        lines = ['| | |', '| --- | --- |']
        lines += [f'| {k} | {v} |' for k, v in rows]
        return '\n'.join(lines)

    def table(self, node):
        rows = []
        for tr in self._trs(node):
            cells = []
            for cell in kids(tr):
                if cell.tag in ('td', 'th'):
                    cells.append(self.inline(cell).replace('|', '\\|'))
            if cells:
                rows.append(cells)
        if not rows:
            return ''
        width = max(len(r) for r in rows)
        rows = [r + [''] * (width - len(r)) for r in rows]
        def line(r):
            return '| ' + ' | '.join(r) + ' |'
        body = '\n'.join(line(r) for r in rows[1:])
        out = line(rows[0]) + '\n| ' + ' | '.join('---' for _ in rows[0]) + ' |'
        if body:
            out += '\n' + body
        return out

    def _trs(self, node):
        found = []
        def walk(n):
            for c in kids(n):
                if c.tag == 'tr':
                    found.append(c)
                elif c.tag != 'table':
                    walk(c)
        walk(node)
        return found

    def figure(self, node):
        fid = node.attrs.get('id', '')
        key = fid[4:] if fid.startswith('fig-') else ''
        if not key:
            for d in self._walk(node):
                if d.attrs.get('data-dg'):
                    key = d.attrs['data-dg']
                    break
        cap = ''
        for c in kids(node):
            if c.tag == 'figcaption' or 'cap' in c.cls:
                cap = self.inline(c)
                break
        alt = (cap or key).replace('[', '(').replace(']', ')')
        block = f'![{alt}]({self.img_prefix}{key}.svg)'
        if cap:
            block += '\n\n' + cap
        return block

    def _walk(self, node):
        for c in kids(node):
            yield c
            yield from self._walk(c)

    def pkgcard(self, node):
        href = md_href(self.src_rel, node.attrs.get('href', ''), self.article_map, self.live)
        name = ''
        for c in self._walk(node):
            if c.tag == 'b':
                name = self.inline(c)
                break
        desc = ''
        for c in kids(node):
            if c.tag == 'p':
                desc = self.inline(c)
        meta = ''
        status = ''
        for c in self._walk(node):
            if 'm' in c.cls and c.tag == 'span':
                meta = self.inline(c)
            elif 'sd' in c.cls:
                status = self.inline(c)
        title = name or 'package'
        lines = [f'### [{title}]({href})' if href else f'### {title}', '']
        if desc:
            lines += [desc, '']
        extra = ' · '.join(x for x in (status, meta) if x)
        if extra:
            lines.append(extra)
        return '\n'.join(lines).strip()

    def links_list(self, node):
        items = []
        for c in kids(node):
            if c.tag == 'a' and not hidden(c, self.lang):
                label = self.inline(c)
                href = md_href(self.src_rel, c.attrs.get('href', ''), self.article_map, self.live)
                if label and href:
                    items.append(f'- [{label}]({href})')
                elif label:
                    items.append(f'- {label}')
        return '\n'.join(items)

    def list(self, node, ordered):
        items = [c for c in kids(node) if c.tag == 'li' and not hidden(c, self.lang)]
        lines = []
        for i, li in enumerate(items, 1):
            if 'checklist' in node.cls:
                mark = '✓' if 'ok' in li.cls else ('◐' if 'half' in li.cls else '○')
                text = self.inline(li)
                lines.append(f'- {mark} {text}'.rstrip())
                continue
            body = self.li_body(li)
            prefix = f'{i}. ' if ordered else '- '
            lines.append(prefix + body.replace('\n', '\n  '))
        return '\n'.join(lines)

    def li_body(self, li):
        complex_ = False
        for c in kids(li):
            if c.tag in ('ul', 'ol', 'p', 'div', 'table', 'figure', 'h2', 'h3', 'h4'):
                complex_ = True
                break
        if not complex_:
            return self.inline(li)
        return self.blocks(li)

    def blocks(self, node):
        chunks = []
        for c in node.children:
            if isinstance(c, str):
                if c.strip():
                    chunks.append(squash(c))
                continue
            piece = self.render(c)
            if piece and piece.strip():
                chunks.append(piece.strip())
        return '\n\n'.join(chunks)

    def render(self, node):
        if hidden(node, self.lang) or node.tag in SKIP_TAGS:
            return ''
        if node.cls & {'bars', 'bars-key', 'swipe-hint'}:
            return ''
        if node.tag == 'figure' or 'diagram' in node.cls:
            return self.figure(node)
        if node.tag == 'table':
            return self.table(node)
        if node.tag in ('ul', 'ol'):
            return self.list(node, ordered=node.tag == 'ol')
        if node.tag in ('h1', 'h2', 'h3', 'h4', 'h5'):
            if 'expanded-h' in node.cls:
                return self.inline(node)
            return self.heading(node)
        if node.tag == 'p' and 'takeaway' in node.cls:
            return self.takeaway(node)
        if node.tag == 'p':
            return self.inline(node)
        if node.tag == 'a' and 'pkgcard' in node.cls:
            return self.pkgcard(node)
        if node.tag == 'li':
            return self.li_body(node)
        if 'facts' in node.cls:
            return self.kv(node, 'fact')
        if 'stats' in node.cls:
            return self.kv(node, 'stat')
        if 'sec-meta' in node.cls:
            text = self.inline(node)
            return f'*{text}*' if text else ''
        if 'grp-h' in node.cls:
            text = self.inline(node)
            return f'### {text}' if text else ''
        if node.cls & {'also', 'toc-foot'}:
            return self.links_list(node)
        if 'pkgcards' in node.cls:
            return self.blocks(node)
        if only_inline(node, self.lang):
            return self.inline(node)
        return self.blocks(node)


def html_to_md(fragment, lang, src_rel, article_map, live, img_prefix):
    root = parse_fragment(fragment)
    md = Md(lang, src_rel, article_map, live, img_prefix)
    text = md.blocks(root)
    text = re.sub(r'\n{3,}', '\n\n', text).strip()
    return text + ('\n' if text else '')


def plain_text(fragment, lang):
    root = parse_fragment(fragment)
    parts = []
    def walk(node):
        for c in node.children:
            if isinstance(c, str):
                parts.append(c)
            elif not hidden(c, lang) and c.tag not in SKIP_TAGS:
                walk(c)
    walk(root)
    return squash(' '.join(parts))


def reading_minutes(text, lang):
    if lang == 'zh':
        n = len(re.findall(r'[\u4e00-\u9fff]', text))
        return max(1, round(n / 450))
    words = re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?", text)
    return max(1, round(len(words) / 220) or 1)


def truncate(text, n):
    text = squash(text)
    if len(text) <= n:
        return text
    cut = text[:n]
    if ' ' in cut:
        head, _, _ = cut.rpartition(' ')
        if len(head) > n * 0.55:
            cut = head
    return cut.rstrip('，。,.、 ') + '…'


def extract_main(raw):
    m = re.search(r'<main id="main">(.*)</main>', raw, re.S)
    if not m:
        raise SystemExit('blog: page has no <main>')
    inner = m.group(1)
    inner = re.sub(r'<footer class="foot">.*</footer>\s*$', '', inner, flags=re.S)
    inner = re.sub(r'<svg class="pd-defs\b.*?</svg>', '', inner, count=1, flags=re.S)
    return inner


def extract_toc(raw):
    m = re.search(r'<aside class="toc"[^>]*>(.*)</aside>', raw, re.S)
    return m.group(1) if m else ''


def extract_lead(raw):
    m = re.search(r'<p class="lead">(.*?)</p>', raw, re.S)
    return m.group(0) if m else ''


def extract_div(raw, class_name):
    needle = f'<div class="{class_name}">'
    i = raw.find(needle)
    if i < 0:
        return ''
    depth, pos = 0, i
    for m in re.finditer(r'<div\b[^>]*>|</div>', raw[i:]):
        depth += -1 if m.group(0).startswith('</') else 1
        if depth == 0:
            pos = i + m.end()
            break
    else:
        raise SystemExit(f'blog: unclosed <div class="{class_name}">')
    return raw[i:pos]


def extract_toc_foot(toc):
    m = re.search(r'<div class="toc-foot">(.*)</div>\s*$', toc, re.S)
    return m.group(1) if m else ''


def specs_of(B):
    specs = [dict(slug='architecture', src='arch/index.html', kind='architecture',
                  title=('Pi 三大框架', 'Pi three frameworks'), nav=('三大框架', 'Three frameworks'),
                  group=('架构篇', 'Architecture')),
             dict(slug='session', src='arch/session/index.html', kind='architecture',
                  title=('会话与状态', 'Session & State'), nav=('会话与状态', 'Session & State'),
                  group=('架构篇', 'Architecture')),
             dict(slug='tools', src='arch/tools/index.html', kind='architecture',
                  title=('工具与执行', 'Tools & Execution'), nav=('工具与执行', 'Tools & Execution'),
                  group=('架构篇', 'Architecture')),
             dict(slug='extensions', src='arch/extensions/index.html', kind='architecture',
                  title=('扩展与进程', 'Extensions & Processes'), nav=('扩展与进程', 'Extensions & Processes'),
                  group=('架构篇', 'Architecture')),
             dict(slug='collab', src='arch/collab/index.html', kind='architecture',
                  title=('协作与权限', 'Collaboration & Roles'), nav=('协作与权限', 'Collaboration & Roles'),
                  group=('架构篇', 'Architecture')),
             dict(slug='evolution', src='arch/evolution/index.html', kind='architecture',
                  title=('架构演进线', 'Architecture Evolution'), nav=('架构演进线', 'Evolution'),
                  group=('架构篇', 'Architecture')),
             dict(slug='overview', src=f'{B.CODE}/index.html', kind='overview',
                  title=('源码篇总览', 'Source overview'), nav=('源码篇总览', 'Source overview'),
                  group=('源码篇', 'Source'))]
    seen = []
    by_slug = {p['slug']: p for p in B.PK}
    for _lid, gname, _blurb, slugs in B.pkgmeta.ARCH_LINES:
        for slug in slugs:
            p = by_slug[slug]
            folder = 'apps' if p.get('root') == 'apps' else 'packages'
            specs.append(dict(slug=p['slug'], src=f'{B.CODE}/{folder}/{p["slug"]}/index.html', kind='pkg', pkg=p,
                              title=(p['slug'], p['slug']), nav=(p['slug'], p['slug']), group=gname))
            seen.append(p['slug'])
    if set(seen) != {p['slug'] for p in B.PK} or len(seen) != len(B.PK):
        raise SystemExit(f'blog: package order drifted {seen}')
    specs.append(dict(slug='roadmap', src=f'{B.CODE}/roadmap/index.html', kind='roadmap',
                      title=('路线图与变更日志', 'Roadmap & changelog'), nav=('路线图', 'Roadmap'),
                      group=('路线图', 'Roadmap')))
    for i, s in enumerate(specs):
        s['n'] = i
        s['md'] = f'{i:02d}-{s["slug"]}.md'
        s['blog'] = f'blog/{s["slug"]}/index.html'
    return specs


def article_map_of(specs):
    return {s['src']: s['blog'] for s in specs}


def standalone_css(static_dir):
    base = (static_dir / 'base.css').read_text()
    dg = (static_dir / 'dg.css').read_text()
    def brace(css, prefix):
        m = re.search(re.escape(prefix) + r'\{([^}]*)\}', css)
        return m.group(1) if m else ''
    light = brace(base, ':root') + brace(dg, ':root')
    rules = re.sub(r':root\{[^}]*\}', '', dg, count=1)
    font = '--font:"PingFang SC","Noto Sans SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif;--mono:ui-monospace,"JetBrains Mono",monospace;'
    return 'svg.pd{' + light + font + '}\nsvg.pd text.en{display:none!important}\n' + rules


def export_svgs(B, css):
    m = re.search(r'<defs>.*</defs>', B.DEFS, re.S)
    if not m:
        raise SystemExit('blog: diagram <defs> missing')
    defs = m.group(0)
    out = {}
    for key in B.FIGS:
        fig = B.FIGS[key]
        raw = fig.svg()
        open_m = re.match(r'(<svg\b[^>]*>)', raw)
        if not open_m:
            raise SystemExit(f'blog: bad svg for {key}')
        bg = f'<rect x="0" y="0" width="{fig.w}" height="{fig.h}" fill="var(--bg)"/>'
        style = '<style>\n' + css + '</style>'
        out[key] = open_m.group(1) + style + defs + bg + raw[open_m.end():] + '\n'
    return out


def dek_pair(raw, spec):
    if spec['kind'] == 'pkg':
        zh, en = spec['pkg']['desc']
        if not zh.endswith('。'):
            zh += '。'
        if not en.endswith('.'):
            en += '.'
        return zh, en
    lead = extract_lead(raw)
    if not lead:
        return spec['title']
    return plain_text(lead, 'zh'), plain_text(lead, 'en')


def extras_html(raw, kind):
    if kind == 'pkg':
        return extract_div(raw, 'facts') + extract_div(raw, 'deps')
    if kind == 'overview':
        return extract_div(raw, 'stats')
    return ''


COPY_JS = '''<script>
(function () {
  var b = document.getElementById('copy-md');
  if (!b) return;
  b.addEventListener('click', function () {
    fetch(b.getAttribute('data-md')).then(function (r) {
      if (!r.ok) throw new Error('md');
      return r.text();
    }).then(function (t) {
      return navigator.clipboard.writeText(t);
    }).then(function () {
      b.setAttribute('data-state', 'ok');
      setTimeout(function () { b.removeAttribute('data-state'); }, 1600);
    }).catch(function () { b.setAttribute('data-state', 'err'); });
  });
})();
</script>'''


def article_head(B, spec, dek, figs, zh_min, en_min, interactive_rel, md_rel):
    T = B.T
    kicker = T((f'{spec["n"]:02d} · {spec["group"][0]}', f'{spec["n"]:02d} · {spec["group"][1]}'))
    if spec['kind'] == 'pkg':
        p = spec['pkg']
        h1 = f'{p["slug"]}<span class="npm">{p["npm"]}{" · private" if p["private"] else ""}</span>'
    else:
        h1 = T(spec['title'])
    dek_html = f'<p class="article-dek">{T(dek)}</p>' if any(dek) else ''
    meta = (
        f'<span>{T((f"{figs} 张图", f"{figs} diagrams"))}</span>'
        f'<span>{T((f"约 {zh_min} 分钟", f"{en_min} min"))}</span>'
        f'<span>{B.esc(B.REF)}</span>'
    )
    actions = f'''<div class="article-actions">
<a class="btn sm primary" href="{html_lib.escape(interactive_rel, quote=True)}">{T(("切换交互版", "Interactive"))}</a>
<a class="btn sm" href="{html_lib.escape(md_rel, quote=True)}" download>{T(("下载 .md", "Download .md"))}</a>
<button class="btn sm" id="copy-md" type="button" data-md="{html_lib.escape(md_rel, quote=True)}"><span class="idle">{T(("复制 Markdown", "Copy Markdown"))}</span><span class="ok">{T(("已复制", "Copied"))}</span><span class="err">{T(("请用下载", "Use download"))}</span></button>
</div>'''
    crumbs = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">{T(("长文版", "Blog"))}</a><span class="sep">/</span><span class="here">{T(spec["nav"])}</span></nav>'
    return f'''<header class="article-head">{crumbs}
<p class="article-kicker">{kicker}</p>
<h1>{h1}</h1>
{dek_html}
<div class="article-meta">{meta}</div>
{actions}</header>'''


def pager(B, spec, specs):
    T = B.T
    i = spec['n']
    def cell(other, direction, cls):
        if other is None:
            return '<span></span>'
        href = posixpath.relpath(other['blog'], posixpath.dirname(spec['blog']))
        arrow = ('← ', '') if direction == 'prev' else ('', ' →')
        label = ('上一篇', 'Previous') if direction == 'prev' else ('下一篇', 'Next')
        return (f'<a class="{cls}" href="{href}"><span class="dir">{T(label)}</span>'
                f'<span class="t">{arrow[0]}{T(other["nav"])}{arrow[1]}</span></a>')
    prev = specs[i - 1] if i else None
    nxt = specs[i + 1] if i + 1 < len(specs) else None
    return f'<nav class="pager" aria-label="Articles">{cell(prev, "prev", "prev")}{cell(nxt, "next", "next")}</nav>'


def write_md(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not text.endswith('\n'):
        text += '\n'
    path.write_text(text)


def markdown_doc(B, spec, dek, figs, zh_min, en_min, body_html, interactive_url, blog_url):
    zh = html_to_md(body_html, 'zh', spec['src'], spec['map'], B.LIVE, 'images/')
    en = html_to_md(body_html, 'en', spec['src'], spec['map'], B.LIVE, 'images/')
    title = spec['title'][0] if spec['kind'] != 'pkg' else spec['slug']
    lines = [
        f'# {title}',
        '',
        dek[0],
        '',
        '| | |',
        '| --- | --- |',
        f'| 图 | {figs} |',
        f'| 阅读 | 约 {zh_min} 分钟 / {en_min} min |',
        f'| 交互版 | [打开]({interactive_url}) |',
        f'| 长文版 | [打开]({blog_url}) |',
        f'| 版本 | Pi {B.REF} (`{B.SHORT}`) |',
        '',
        zh.rstrip(),
        '',
        '---',
        '',
        '# English',
        '',
        dek[1],
        '',
        f'*{figs} diagrams · {en_min} min · [Interactive]({interactive_url}) · [Blog]({blog_url})*',
        '',
        en.rstrip(),
        '',
    ]
    return '\n'.join(lines)


def readme_md(B, specs):
    lines = [
        '# 图解 Pi Agent · 长文版',
        '',
        f'与网站交互版同一份 `build/` 数据生成的长文（中文在前，英文在后）。交互版：{B.LIVE} · 长文版：{B.LIVE}blog/',
        '',
        f'Pi {B.REF}（`{B.SHORT}`）。图是独立 SVG（浅色、中文标签；英文文本在 SVG 里，`text.en` 默认隐藏）。重新生成：`PI_OUT=../site python3 build/build.py`。',
        '',
        '这些 `.md` 可以直接在 GitHub 阅读，也可以整夹复制到其它平台。微信等不显示 SVG 时，用本地工具批量转 PNG（不随仓库提交，避免体积）：',
        '',
        '```bash',
        'for f in blog/images/*.svg; do rsvg-convert -w 1600 "$f" -o "${f%.svg}.png"; done',
        '# 然后把文中的 images/xxx.svg 换成 images/xxx.png',
        '```',
        '',
        '`rsvg-convert` 来自 `librsvg2-bin`。也可以用 `resvg` 或 `cairosvg`。',
        '',
        '| | 长文 | 图 | 阅读 |',
        '| --- | --- | --- | --- |',
    ]
    for s in specs:
        lines.append(f'| {s["n"]:02d} | [{s["title"][0]}]({s["md"]}) | {s["figs"]} | 约 {s["zh_min"]} 分钟 |')
    lines += ['', 'English titles follow each article under the `English` heading.', '']
    return '\n'.join(lines)


def index_page(B, specs):
    T = B.T
    total_min = sum(s['zh_min'] for s in specs)
    total_figs = sum(s['figs'] for s in specs)
    intro = f'''<header class="article-head">
<p class="article-kicker">{T(("长文版", "Blog"))}</p>
<h1>{T(("按顺序读完 Pi", "Read Pi straight through"))}</h1>
<p class="article-dek">{T((f"和交互版同一份源码数据生成的 {len(specs)} 篇长文，共 {total_figs} 张图。没有折叠面板：每一节、每一张表、每一张图都按页面顺序展开。", f"{len(specs)} long articles generated from the same source as the interactive site, {total_figs} diagrams in all. Nothing is collapsed: every section, table and diagram is expanded in page order."))}</p>
<div class="article-meta"><span>{T((f"{len(specs)} 篇", f"{len(specs)} articles"))}</span><span>{T((f"{total_figs} 张图", f"{total_figs} diagrams"))}</span><span>{T((f"约 {total_min} 分钟", f"{total_min} min"))}</span></div>
<div class="article-actions"><a class="btn sm" href="md/README.md">{T(("目录 Markdown", "Markdown index"))}</a><a class="btn sm" href="../index.html">{T(("返回交互版总览", "Interactive overview"))}</a></div>
</header>'''
    toc, body, last = [], [intro], None
    for s in specs:
        if s['group'] != last:
            toc.append(f'<div class="toc-g">{T(s["group"])}</div>')
            body.append(f'<div class="grp-h" id="g-{s["n"]}">{T(s["group"])}</div>')
            last = s['group']
        toc.append(f'<a href="#{s["slug"]}"><span class="no">{s["n"]:02d}</span><span>{T(s["nav"])}</span></a>')
        inter = posixpath.relpath(s['src'], 'blog')
        body.append(f'''<article class="blog-entry" id="{s["slug"]}">
<p class="article-kicker">{s["n"]:02d}</p>
<h2><a href="{s["slug"]}/index.html">{T(s["title"] if s["kind"] != "pkg" else (s["slug"], s["slug"]))}</a></h2>
<p class="sum">{T(s["summary"])}</p>
<div class="article-meta"><span>{T((f'{s["figs"]} 张图', f'{s["figs"]} diagrams'))}</span><span>{T((f'约 {s["zh_min"]} 分钟', f'{s["en_min"]} min'))}</span></div>
<div class="row"><a class="btn sm primary" href="{s["slug"]}/index.html">{T(("阅读长文", "Read"))}</a><a class="btn sm" href="{inter}">{T(("交互版", "Interactive"))}</a><a class="btn sm" href="md/{s["md"]}" download>{T(("下载 .md", "Download .md"))}</a></div>
</article>''')
    desc = f'{len(specs)} long-form articles for Pi {B.REF}, generated from the same source as the interactive site.'
    B.page('blog/index.html', (f'长文版 · {B.SITE[0]}', f'Blog · {B.SITE[1]}'),
           ''.join(body), 'blog', ''.join(toc), hero='', body_attrs=' class="blog blog-index"',
           extra_css=('blog.css',), desc=desc, rewrite_prefix=False)


def verify(B, specs, pages_before):
    fig_owner = {}
    for s in specs:
        src = (B.OUT / s['src']).read_text()
        blog = (B.OUT / s['blog']).read_text()
        src_main = extract_main(src)
        src_figs = re.findall(r'data-dg="([^"]+)"', src_main)
        blog_figs = re.findall(r'data-dg="([^"]+)"', blog)
        if src_figs != blog_figs:
            raise SystemExit(f'blog: diagram mismatch in {s["slug"]}: {set(src_figs) ^ set(blog_figs)}')
        for key in src_figs:
            if key in fig_owner:
                raise SystemExit(f'blog: diagram {key} is on both {fig_owner[key]} and {s["slug"]}')
            fig_owner[key] = s['slug']
        src_ids = set(re.findall(r'<section\b[^>]*\sid="([^"]+)"', src)) - {'top'}
        missing = [i for i in src_ids if f'id="{i}"' not in blog]
        if missing:
            raise SystemExit(f'blog: {s["slug"]} dropped sections {missing}')
        if src_main.count('<tr') != extract_main(blog).count('<tr'):
            raise SystemExit(f'blog: {s["slug"]} table row count changed')
        details = re.findall(r'<details\b([^>]*)>', blog)
        for attrs in details:
            if 'pkgsw' not in attrs and 'versw' not in attrs:
                raise SystemExit(f'blog: collapsed <details> left in {s["slug"]}: {attrs}')
        if f'id="copy-md"' not in blog or '切换交互版' not in blog:
            raise SystemExit(f'blog: {s["slug"]} is missing the switcher or copy button')
    if set(fig_owner) != set(B.FIGS):
        raise SystemExit(f'blog: diagram coverage {set(B.FIGS) ^ set(fig_owner)}')
    if set(DEEP) != {p['slug'] for p in B.PK}:
        raise SystemExit(f'blog: DEEP map drifted from packages: {set(DEEP) ^ {p["slug"] for p in B.PK}}')
    by_slug = {s['slug']: (B.OUT / s['blog']).read_text() for s in specs}
    for slug, mod_name in DEEP.items():
        mod = getattr(B, mod_name)
        page = by_slug[slug]
        for sec in mod.SECTIONS:
            if f'id="{sec["id"]}"' not in page or f'data-dg="{sec["diagram"]}"' not in page:
                raise SystemExit(f'blog: {slug} missing deep section {sec["id"]} / {sec["diagram"]}')
        for sid in ('api', 'ext', 'tests', 'xref'):
            if f'id="{sid}"' not in page:
                raise SystemExit(f'blog: {slug} missing #{sid}')
    joined = '\n'.join(by_slug.values())
    for sid in B.V1:
        if f'id="{sid}"' not in joined:
            raise SystemExit(f'blog: first-edition section {sid} has no article')
    blog_pages = [r for r in B.PAGES if r not in pages_before]
    if set(blog_pages) != {s['blog'] for s in specs} | {'blog/index.html'}:
        raise SystemExit(f'blog: page list {blog_pages}')
    # internal links inside the blog tree (github links are shoot2's job)
    bad = []
    id_cache = {}
    def ids(path):
        if path not in id_cache:
            id_cache[path] = set(re.findall(r'\sid="([^"]+)"', path.read_text()))
        return id_cache[path]
    for rel in blog_pages:
        f = B.OUT / rel
        for url in re.findall(r'\s(?:href|src)="([^"]*)"', f.read_text()):
            url = html_lib.unescape(url)
            if url.startswith(('http:', 'https:', 'data:', 'mailto:', '//')):
                continue
            parts = urlsplit(url)
            tgt = (f.parent / unquote(parts.path)).resolve() if parts.path else f
            if not tgt.exists():
                bad.append((rel, url, 'missing'))
                continue
            if parts.fragment and tgt.suffix == '.html' and parts.fragment not in ids(tgt):
                bad.append((rel, url, 'anchor ' + parts.fragment))
    if bad:
        raise SystemExit('blog: broken internal links:\n' + '\n'.join(f'  {b}' for b in bad[:25]))
    for s in specs:
        md_path = BLOG / s['md']
        text = md_path.read_text()
        for img in re.findall(r'!\[[^\]]*\]\(([^)]+)\)', text):
            if not (md_path.parent / img).exists():
                bad.append((s['md'], img, 'image'))
        if s['slug'] not in text and s['kind'] != 'architecture':
            pass
    if bad:
        raise SystemExit('blog: broken markdown images:\n' + '\n'.join(map(str, bad[:25])))
    # hosted copy matches the repo copy
    for s in specs:
        a = (BLOG / s['md']).read_text()
        b = (B.OUT / 'blog' / 'md' / s['md']).read_text()
        if a != b:
            raise SystemExit(f'blog: site markdown drifted from repo for {s["md"]}')


def generate(B):
    """Write site/blog, site/blog/md and <repo>/blog from the pages already in B.OUT."""
    if set(DEEP) != {p['slug'] for p in B.PK}:
        raise SystemExit('blog: update DEEP to match pkgmeta.PKGS')
    specs = specs_of(B)
    amap = article_map_of(specs)
    for s in specs:
        s['map'] = amap
    if BLOG.exists():
        shutil.rmtree(BLOG)
    (BLOG / 'images').mkdir(parents=True)
    css = standalone_css(HERE / 'static')
    svgs = export_svgs(B, css)
    for key, data in svgs.items():
        (BLOG / 'images' / f'{key}.svg').write_text(data)
    pages_before = list(B.PAGES)
    for spec in specs:
        raw = (B.OUT / spec['src']).read_text()
        main = extract_main(raw)
        toc = extract_toc(raw)
        foot = extract_toc_foot(toc)
        extra = extras_html(raw, spec['kind'])
        body = extra + main
        if foot.strip():
            if 'id="also"' in body:
                raise SystemExit(f'blog: id=also already used on {spec["slug"]}')
            body += f'<section class="sec" id="also"><h2>{B.T(("延伸", "Also see"))}</h2><div class="also">{foot}</div></section>'
        body = expand_details(body)
        dek = dek_pair(raw, spec)
        spec['dek'] = dek
        spec['summary'] = (truncate(dek[0], 180), truncate(dek[1], 200))
        figs = len(re.findall(r'data-dg="([^"]+)"', main))
        spec['figs'] = figs
        measure = extra + main
        spec['zh_min'] = reading_minutes(plain_text(measure, 'zh'), 'zh')
        spec['en_min'] = reading_minutes(plain_text(measure, 'en'), 'en')
        interactive_url = B.LIVE + spec['src']
        blog_url = B.LIVE + spec['blog'][:-len('index.html')]
        md = markdown_doc(B, spec, dek, figs, spec['zh_min'], spec['en_min'], body, interactive_url, blog_url)
        write_md(BLOG / spec['md'], md)
        html_body = rewrite_links(body, spec['src'], spec['blog'], amap)
        toc_html = rewrite_links(toc, spec['src'], spec['blog'], amap) if '<a ' in toc else ''
        interactive_rel = posixpath.relpath(spec['src'], posixpath.dirname(spec['blog']))
        md_rel = posixpath.relpath(f'blog/md/{spec["md"]}', posixpath.dirname(spec['blog']))
        head = article_head(B, spec, dek, figs, spec['zh_min'], spec['en_min'], interactive_rel, md_rel)
        page_body = head + html_body + pager(B, spec, specs) + COPY_JS
        desc = truncate(dek[1], 180) or f'{spec["slug"]} — Pi {B.REF}'
        B.page(spec['blog'], (f'{spec["title"][0]} · {B.SITE[0]}', f'{spec["title"][1]} · {B.SITE[1]}'),
               page_body, 'blog', toc_html, spec['slug'] if spec['kind'] == 'pkg' else None,
               body_attrs=' class="blog"', extra_css=('blog.css',), desc=desc, rewrite_prefix=False)
    write_md(BLOG / 'README.md', readme_md(B, specs))
    hosted = B.OUT / 'blog' / 'md'
    if hosted.exists():
        shutil.rmtree(hosted)
    shutil.copytree(BLOG, hosted)
    index_page(B, specs)
    verify(B, specs, pages_before)
    print('blog', len(specs), 'articles', len(svgs), 'svgs', 'md', BLOG)
