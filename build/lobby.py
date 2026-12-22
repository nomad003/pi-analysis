"""Thin, version-independent homepage lobby."""


def build(B, n_slides):
    T = B.T
    P = '{P}'
    C = '{C}'
    fig = B.FIGS['fw_planes']
    cap = ('两个阅读平面，以及 CLI 与 Roam 两条运行时',
           'Two reading planes, and the CLI and Roam runtime lines')
    diagram = (f'<figure class="diagram" id="fig-fw_planes"><figcaption><span class="cap">{T(cap)}</span>'
               f'<button class="iconbtn expand" type="button" data-i18n-title="放大查看|Enlarge">{B.ICON["expand"]}</button></figcaption>'
               f'<div class="diagram-body"><div class="swipe-hint">{T(("← 左右滑动查看，点击放大 →", "← swipe to scroll, tap to enlarge →"))}</div>'
               f'<div class="dg" data-dg="fw_planes" aria-label="Two planes diagram">{fig.svg()}</div></div></figure>')
    body = f'''<section class="sec L-coding" id="planes" aria-labelledby="h-planes">
<div class="sec-meta"><span class="sec-no">01</span></div>
<h2 id="h-planes">{T(("先看全局", "The whole map"))}</h2>
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("这个站点分成两个平面：架构篇讲为什么，源码篇对照某一版代码看怎么写。版本切换只发生在源码篇。", "This site has two planes: Architecture explains why; Source Reference shows how one snapshot is written. Version switching happens only inside Source."))}</p>
{diagram}
</section>
<section class="sec L-agent" id="enter" aria-labelledby="h-enter">
<div class="sec-meta"><span class="sec-no">02</span></div>
<h2 id="h-enter">{T(("从这里进入", "Start here"))}</h2>
<div class="lobby-cards">
<div class="entry-card L-coding">
<span class="kicker">{T(("架构篇", "Architecture"))}</span>
<b>{T(("先懂为什么", "Understand why first"))}</b>
<p>{T(("版本无关的心智模型：三大框架、核心机制、演进线。不写源码行号。", "Version-independent mental models: the three frameworks, core mechanisms, and the evolution line. No source line numbers."))}</p>
<a class="go" href="{P}arch/index.html">{T(("打开架构篇 →", "Open Architecture →"))}</a>
</div>
<div class="entry-card L-agent">
<span class="kicker">{T(("源码篇", "Source Reference"))}</span>
<b>{T(("对照代码看怎么写", "Read how it is written"))}</b>
<p>{T(("按快照浏览包与应用。默认进入最新的 v1.10.0；也可以直接打开冻结的 v1.1.0。", "Browse packages and apps by snapshot. The default is the latest v1.10.0; the frozen v1.1.0 snapshot is one click away."))}</p>
<span class="pills"><a href="{C}index.html">v1.10.0</a><a href="{P}code/v1.1.0/index.html">v1.1.0</a></span>
<a class="go" href="{C}index.html">{T(("打开源码篇 →", "Open Source →"))}</a>
</div>
</div>
<p class="note lobby-more">{T(("衍生阅读：", "Derived views: "))}
<a href="{P}blog/index.html">{T(("长文版", "Blog"))}</a>
 · <a href="{P}slides.html">{T((f"幻灯片 · {n_slides} 页", f"Slides · {n_slides} pages"))}</a></p>
</section>'''
    toc = B.toc_build([(('首页', 'Home'), [
        (1, 'planes', ('先看全局', 'The whole map'), 'coding'),
        (2, 'enter', ('从这里进入', 'Start here'), 'agent'),
    ])], [
        f'<a href="{P}arch/index.html">{T(("架构篇", "Architecture"))}</a>',
        f'<a href="{C}index.html">{T(("源码篇 v1.10.0", "Source v1.10.0"))}</a>',
        f'<a href="{P}blog/index.html">{T(("长文版", "Blog"))}</a>',
        f'<a href="{P}slides.html">{T(("幻灯片", "Slides"))}</a>',
    ])
    hero = f'''<section class="hero" id="top"><div class="wrap"><div>
<span class="eyebrow">{T(("版本无关的入口", "A version-independent lobby"))}</span>
<h1>{T(("图解 <grad>Pi Agent</grad>", "<grad>Pi Agent</grad>,<br>Illustrated"), cls="h1")}</h1>
<p class="lead">{T(("先建立心智模型，再按快照对照源码。首页不再同时充当某一版的包目录。", "Build the mental model first, then read one source snapshot. The homepage is no longer also a package index for a single release."))}</p>
<div class="cta"><a class="btn primary" href="{P}arch/index.html">{T(("架构篇", "Architecture"))} →</a><a class="btn" href="{C}index.html">{T(("源码篇 v1.10.0", "Source v1.10.0"))}</a><a class="btn" href="{P}blog/index.html">{T(("长文版", "Blog"))}</a></div>
</div></div></section>'''
    moved = {
        'loop': 'code/v1.10.0/packages/agent-core/index.html#loop',
        'toolexec': 'code/v1.10.0/packages/agent-core/index.html#toolexec',
        'providers': 'code/v1.10.0/packages/pi-ai/index.html#providers',
        'session': 'code/v1.10.0/packages/coding-agent/index.html#session',
        'compaction': 'code/v1.10.0/packages/coding-agent/index.html#compaction',
        'extensions': 'code/v1.10.0/packages/coding-agent/index.html#extensions',
        'modes': 'code/v1.10.0/packages/coding-agent/index.html#modes',
        'tui': 'code/v1.10.0/packages/tui/index.html#tui',
        'pkgs': 'code/v1.10.0/index.html#pkgs',
        'frameworks': 'arch/index.html',
    }
    import json
    B.page('index.html', (f'{B.SITE[0]} · 首页', f'{B.SITE[1]} · Home'),
           body, 'hub', toc, hero=hero,
           body_attrs=f' data-moved="{B.esc(json.dumps(moved))}"',
           desc='Pi Agent, Illustrated: a version-independent lobby into Architecture and Source Reference.')
