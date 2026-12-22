#!/usr/bin/env python3
"""Archive a frozen site snapshot and keep version chrome on archived pages.

The current `build/` tree always generates the latest snapshot at the site root.
Older editions are copied from a git tag of this repo into `site/v/<id>/`.
This module does not rebuild those editions; it only extracts the already-built
HTML and injects a banner plus the shared version switcher so archived pages
can jump back to the latest snapshot or the version-independent architecture
layer. Relative asset links inside the snapshot keep working because the whole
tree is preserved.
"""
import json
import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
MANIFEST = json.loads((HERE / 'versions.json').read_text())

BANNER_CSS = '''
.snap-banner{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between;
  padding:10px 32px;border-bottom:1px solid var(--border);background:color-mix(in srgb,var(--accent) 10%,var(--bg));
  font-size:13.5px;color:var(--text-2)}
.snap-banner a{font-weight:600}
.versw{position:relative}
.versw>summary{list-style:none;display:flex;align-items:center;gap:6px;cursor:pointer;color:var(--text-2);
  font:600 12px var(--mono);padding:5px 9px;border:1px solid var(--border);border-radius:8px;background:var(--surface);white-space:nowrap}
.versw>summary::-webkit-details-marker{display:none}
.versw[open]>summary,.versw>summary:hover{color:var(--text);border-color:var(--border-2)}
.vermenu{position:absolute;top:calc(100% + 8px);right:0;z-index:80;min-width:240px;background:var(--surface);
  border:1px solid var(--border-2);border-radius:12px;box-shadow:var(--shadow);padding:8px;display:grid;gap:2px}
.vermenu a{display:block;padding:8px 10px;border-radius:8px;color:var(--text-2);font-size:13.5px}
.vermenu a:hover,.vermenu a.on{background:var(--bg-2);color:var(--text);text-decoration:none}
.vermenu .g{font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--text-3);padding:8px 10px 4px}
'''

SWITCH_JS = '''<script>
(function(){
  var sw=document.querySelector('.versw');
  if(!sw) return;
  document.addEventListener('click',function(e){ if(sw.open && !e.target.closest('.versw')) sw.open=false; });
  document.addEventListener('keydown',function(e){ if(e.key==='Escape' && sw.open){ sw.open=false; sw.querySelector('summary').focus(); } });
})();
</script>'''


def prefix_for(relpath, extra=0):
    depth = relpath.count('/') + extra
    return '../' * depth


def switcher_html(prefix, current, snapshot_home=None):
    items = []
    arch = MANIFEST['architecture']
    on = ' on' if current == 'architecture' else ''
    items.append(f'<div class="g"><span class="zh" lang="zh-CN">独立层</span><span class="en" lang="en">Independent</span></div>')
    items.append(f'<a class="{on.strip()}" href="{prefix}{arch["path"]}"><span class="zh" lang="zh-CN">{arch["label"][0]}</span><span class="en" lang="en">{arch["label"][1]}</span></a>')
    items.append('<div class="g"><span class="zh" lang="zh-CN">源码快照</span><span class="en" lang="en">Snapshots</span></div>')
    for v in MANIFEST['versions']:
        href = prefix + (v['path'] + 'index.html' if v['path'] else 'index.html')
        if snapshot_home is not None and current == v['id'] and v['path']:
            href = snapshot_home + 'index.html'
        on = ' on' if current == v['id'] else ''
        items.append(f'<a class="{on.strip()}" href="{href}"><span class="zh" lang="zh-CN">{v["label"][0]}</span><span class="en" lang="en">{v["label"][1]}</span></a>')
    label = next((v['id'] for v in MANIFEST['versions'] if v['id'] == current), current)
    if current == 'architecture':
        label_html = '<span class="zh" lang="zh-CN">架构</span><span class="en" lang="en">Architecture</span>'
    else:
        label_html = label
    return (f'<details class="versw"><summary aria-label="Version">{label_html}'
            f'<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>'
            f'</summary><nav class="vermenu" aria-label="Versions">{"".join(items)}</nav></details>')


def banner_html(prefix, version_id):
    latest = MANIFEST['latest']
    return (f'<div class="snap-banner" role="status">'
            f'<span><span class="zh" lang="zh-CN">你正在查看冻结快照 <b>{version_id}</b>。页面、图和源码链接都属于这一版。</span>'
            f'<span class="en" lang="en">You are viewing the frozen <b>{version_id}</b> snapshot. Pages, diagrams and source links belong to this edition.</span></span>'
            f'<span><a href="{prefix}index.html"><span class="zh" lang="zh-CN">回到最新 {latest}</span><span class="en" lang="en">Back to latest {latest}</span></a>'
            f' · <a href="{prefix}architecture/index.html"><span class="zh" lang="zh-CN">三大框架</span><span class="en" lang="en">Three frameworks</span></a></span></div>')


def inject_page(html, relpath, version_id):
    # Always re-extract before patching; skip only if a previous patch used the site-root prefix.
    if 'class="snap-banner"' in html and '../../../../architecture/index.html' in html or (
            'class="snap-banner"' in html and relpath.count('/') == 0 and '../../architecture/index.html' in html):
        return html
    if 'class="snap-banner"' in html:
        # Drop a previous patch so a prefix fix can be reapplied.
        html = re.sub(r'<style>\s*\.snap-banner\{.*?</style>\n?', '', html, count=1, flags=re.S)
        html = re.sub(r'<div class="snap-banner".*?</div>', '', html, count=1, flags=re.S)
        html = re.sub(r'<details class="versw">.*?</details>', '', html, count=1, flags=re.S)
        html = html.replace(SWITCH_JS + '\n', '').replace(SWITCH_JS, '')
    # Archived pages sit under site/v/<id>/, so site-root links need two extra levels.
    prefix = prefix_for(relpath, extra=2)
    snap_home = prefix_for(relpath)
    if 'snap-banner{' not in html:
        html = html.replace('</head>', f'<style>{BANNER_CSS}</style>\n</head>', 1)
    switch = switcher_html(prefix, version_id, snapshot_home=snap_home)
    if 'class="versw"' not in html:
        if '<span class="spacer"></span>' in html:
            html = html.replace('<span class="spacer"></span>', switch + '<span class="spacer"></span>', 1)
        elif '<div class="hud-l">' in html:
            html = html.replace('<div class="hud-l">', '<div class="hud-l">' + switch, 1)
        else:
            html = html.replace('<body', '<body', 1)
            html = re.sub(r'(<body\b[^>]*>)', r'\1' + switch, html, count=1)
    if 'class="snap-banner"' not in html:
        html = re.sub(r'(<body\b[^>]*>)', r'\1' + banner_html(prefix, version_id), html, count=1)
    if SWITCH_JS not in html:
        html = html.replace('</body>', SWITCH_JS + '\n</body>', 1)
    return html


def patch_tree(root, version_id):
    n = 0
    for path in sorted(root.rglob('*.html')):
        rel = path.relative_to(root).as_posix()
        text = path.read_text()
        new = inject_page(text, rel, version_id)
        if new != text:
            path.write_text(new)
            n += 1
    return n


def archive_from_tag(tag, dest):
    dest = Path(dest)
    if dest.exists():
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.parent / ('.extract-' + dest.name)
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    archive = subprocess.check_output(['git', '-C', str(REPO), 'archive', tag, 'site'])
    subprocess.run(['tar', '-x', '-C', str(tmp)], input=archive, check=True)
    shutil.move(str(tmp / 'site'), str(dest))
    shutil.rmtree(tmp, ignore_errors=True)
    return patch_tree(dest, tag if tag.startswith('v') else 'v' + tag)


def snapshot_pages(site_root):
    pages = []
    vdir = Path(site_root) / 'v'
    if not vdir.exists():
        return pages
    for html in sorted(vdir.rglob('*.html')):
        pages.append(html.relative_to(site_root).as_posix())
    return pages


if __name__ == '__main__':
    import sys
    tag = sys.argv[1] if len(sys.argv) > 1 else 'v1.1.0'
    dest = REPO / 'site' / 'v' / tag
    print('archived', dest, 'patched', archive_from_tag(tag, dest))
