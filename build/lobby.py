"""Editorial cover / guided front page for the version-independent homepage."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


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

    versions = json.loads((HERE / 'versions.json').read_text())['versions']
    n_snaps = len(versions)
    n_figs = len(B.FIGS)
    n_fw = 3
    n_topics = 6  # three frameworks + session, tools, extensions, collab, evolution

    def pills(items):
        return '<span class="pills">' + ''.join(
            f'<a href="{href}">{T(lab) if isinstance(lab, tuple) else lab}</a>' for href, lab in items
        ) + '</span>'

    stats = ''.join(
        f'<div class="stat"><div class="n">{n}</div><div class="k">{T(lab)}</div></div>'
        for n, lab in (
            (str(n_fw), ('个核心框架', 'core frameworks')),
            (str(n_topics), ('个架构主题', 'architecture topics')),
            (str(n_snaps), ('枚源码快照', 'source snapshots')),
            (str(n_figs), ('张手绘架构图', 'hand-laid diagrams')),
        )
    )

    fw_cards = f'''<div class="fw-cards">
<article class="fw-card L-coding">
<span class="kicker">Pi CLI</span>
<b>{T(("单进程本地终端编码代理", "Single-process local terminal coding agent"))}</b>
<p>{T(("一个人、一个终端、一条内存循环。会话落在本地 JSONL 树，不依赖 durable 或 chord。", "One person, one terminal, one in-memory loop. The session lands in a local JSONL tree; it does not depend on durable or chord."))}</p>
<p class="runtime"><span class="rk">{T(("运行时", "Runtime"))}</span><code>coding-agent</code> + <code>agent-core</code></p>
<span class="jumps"><a href="{P}arch/index.html#cli">{T(("架构 · Pi CLI →", "Architecture · Pi CLI →"))}</a><a href="{C}packages/coding-agent/index.html">{T(("源码 · coding-agent →", "Source · coding-agent →"))}</a></span>
</article>
<article class="fw-card L-agent">
<span class="kicker">Pi Durable</span>
<b>{T(("可嵌入的可恢复运行时", "Embeddable resumable runtime"))}</b>
<p>{T(("事务状态机：先提交再展示，存储可插拔，等待时可以 park。它可以单独嵌入，不必带上 CLI 或 Roam。", "A transactional state machine: commit before show, pluggable storage, and park while waiting. It can be embedded on its own, without the CLI or Roam."))}</p>
<p class="runtime"><span class="rk">{T(("运行时", "Runtime"))}</span><code>durable</code> + <code>chord</code></p>
<span class="jumps"><a href="{P}arch/index.html#durable">{T(("架构 · Pi Durable →", "Architecture · Pi Durable →"))}</a><a href="{C}packages/durable/index.html">{T(("源码 · durable →", "Source · durable →"))}</a></span>
</article>
<article class="fw-card L-modes">
<span class="kicker">Pi Roam</span>
<b>{T(("自托管多人代理平台", "Self-hosted multi-user agent platform"))}</b>
<p>{T(("口号是「每人一个 Pi」。建在 Durable 与 Chord 上，不取代 CLI。v1.10.0 快照路径仍是 `apps/p4`，v1.11.0 起改名为 `apps/roam`。", "The line is “one Pi per person”. Built on Durable and Chord; it does not replace the CLI. The v1.10.0 snapshot path is still `apps/p4`; from v1.11.0 it is renamed `apps/roam`."))}</p>
<p class="runtime"><span class="rk">{T(("运行时", "Runtime"))}</span><code>apps/p4</code> → <code>apps/roam</code></p>
<span class="jumps"><a href="{P}arch/index.html#roam">{T(("架构 · Pi Roam →", "Architecture · Pi Roam →"))}</a><a href="{C}apps/p4/index.html">{T(("源码 · apps/p4 →", "Source · apps/p4 →"))}</a></span>
</article>
</div>'''

    arch_pills = pills([
        (f'{P}arch/index.html', ('三大框架', 'Three frameworks')),
        (f'{P}arch/session/index.html', ('会话与状态', 'Session & State')),
        (f'{P}arch/tools/index.html', ('工具与执行', 'Tools & Execution')),
        (f'{P}arch/extensions/index.html', ('扩展与进程', 'Extensions & Processes')),
        (f'{P}arch/collab/index.html', ('协作与权限', 'Collaboration & Roles')),
        (f'{P}arch/evolution/index.html', ('架构演进线', 'Evolution')),
    ])
    src_pills = pills([
        (f'{C}index.html#pkgs', ('全部包', 'All packages')),
        (f'{C}index.html#line-base', ('共享底座', 'Shared Base')),
        (f'{C}index.html#line-cli', ('CLI 线', 'CLI Line')),
        (f'{C}index.html#line-platform', ('平台线', 'Platform Line')),
        (f'{C}index.html#line-eng', ('工程与评测', 'Engineering & Evals')),
        (f'{C}index.html', 'v1.10.0'),
        (f'{P}code/v1.1.0/index.html', 'v1.1.0'),
    ])

    def path_card(layer, kicker, title, blurb, steps):
        items = ''.join(
            f'<li><a href="{href}"><span class="sn">{i:02d}</span><span>{T(lab)}</span></a></li>'
            for i, (href, lab) in enumerate(steps, 1)
        )
        return (f'<article class="path-card {layer}"><span class="kicker">{T(kicker)}</span>'
                f'<b>{T(title)}</b><p>{T(blurb)}</p><ol class="path-steps">{items}</ol></article>')

    paths = '<div class="path-cards">' + ''.join([
        path_card('L-coding', ('约 10 分钟', 'About 10 minutes'),
                  ('全局心智模型', 'Global mental model'),
                  ('先分清三大框架，再看演进线，最后用长文或幻灯片收束。',
                   'Start with the three frameworks, then the evolution line, then close with the blog or slides.'),
                  [
                      (f'{P}arch/index.html', ('三大框架', 'Three frameworks')),
                      (f'{P}arch/evolution/index.html', ('架构演进线', 'Architecture Evolution')),
                      (f'{P}blog/index.html', ('长文版', 'Blog')),
                      (f'{P}slides.html', ('幻灯片', 'Slides')),
                  ]),
        path_card('L-agent', ('定制 CLI', 'Customise a CLI'),
                  ('做一台 CLI Coding Agent', 'Build or customise a CLI coding agent'),
                  ('会话怎么落盘，工具怎么执行，再对照 coding-agent 与 agent-core 的实现。',
                   'How sessions persist, how tools run, then the coding-agent and agent-core implementations.'),
                  [
                      (f'{P}arch/session/index.html', ('会话与状态', 'Session & State')),
                      (f'{P}arch/tools/index.html', ('工具与执行', 'Tools & Execution')),
                      (f'{C}packages/coding-agent/index.html', ('coding-agent', 'coding-agent')),
                      (f'{C}packages/agent-core/index.html', ('agent-core', 'agent-core')),
                  ]),
        path_card('L-modes', ('平台线', 'Platform line'),
                  ('做长驻或多用户平台', 'Build a long-running or multi-user platform'),
                  ('先看协作与角色，再进入 durable、chord，以及 v1.10.0 快照里的 apps/p4。',
                   'Start with collaboration and roles, then durable, chord, and apps/p4 in the v1.10.0 snapshot.'),
                  [
                      (f'{P}arch/collab/index.html', ('协作与权限', 'Collaboration & Roles')),
                      (f'{C}packages/durable/index.html', ('durable', 'durable')),
                      (f'{C}packages/chord/index.html', ('chord', 'chord')),
                      (f'{C}apps/p4/index.html', ('apps/p4', 'apps/p4')),
                  ]),
    ]) + '</div>'

    timeline = f'''<ol class="evo-line">
<li class="L-tui"><a href="{P}code/v1.1.0/index.html"><span class="when">v1.1.0</span><b>{T(("单机 CLI 冻结快照", "Frozen single-machine CLI snapshot"))}</b><p>{T(("远程会话还靠 client / protocol / server。本站把这一版冻在源码篇。", "Remote sessions still used client / protocol / server. This site freezes that edition in Source Reference."))}</p><span class="go">{T(("打开 v1.1.0 →", "Open v1.1.0 →"))}</span></a></li>
<li class="L-coding"><a href="{C}index.html"><span class="when">v1.10.0</span><b>{T(("双运行时 + P4 平台", "Dual runtime + P4 platform"))}</b><p>{T(("删掉远程三件套，durable + chord 成为平台线，CLI 回到单进程。当前完整源码对照。", "The remote trio left, durable + chord became the platform line, and the CLI returned to one process. The current full source reference."))}</p><span class="go">{T(("打开 v1.10.0 →", "Open v1.10.0 →"))}</span></a></li>
<li class="L-modes"><a href="{P}arch/evolution/index.html"><span class="when">v1.11.0</span><b>{T(("Pi Roam Public Alpha", "Pi Roam Public Alpha"))}</b><p>{T(("`apps/p4` 改名为 `apps/roam`。概念说明在架构演进线，不另做源码快照。", "`apps/p4` is renamed to `apps/roam`. The concept write-up lives on the evolution page; there is no separate source snapshot."))}</p><span class="go">{T(("阅读演进线 →", "Read the evolution line →"))}</span></a></li>
</ol>'''

    derived = f'''<div class="derived-cards">
<a class="derived-card L-coding" href="{P}blog/index.html">
<span class="kicker">{T(("长文版", "Blog"))}</span>
<b>{T(("同一份事实的长文阅读", "The same facts, as long-form articles"))}</b>
<p>{T(("架构篇与源码篇的每一页都有对应长文，适合按顺序读完一条线。", "Every Architecture and Source page has a matching article, for reading one line from start to finish."))}</p>
<span class="go">{T(("打开长文版 →", "Open the blog →"))}</span>
</a>
<a class="derived-card L-agent" href="{P}slides.html">
<span class="kicker">{T(("幻灯片", "Slides"))}</span>
<b>{T((f"{n_slides} 页演示", f"{n_slides}-slide deck"))}</b>
<p>{T(("把全局图和关键机制收成可离线播放的幻灯片。", "The global map and key mechanisms, as an offline slide deck."))}</p>
<span class="go">{T(("打开放映 →", "Open slides →"))}</span>
</a>
</div>'''

    body = f'''<section class="sec L-coding" id="frameworks" aria-labelledby="h-frameworks">
<div class="sec-h"><div><p class="sec-k">Frameworks</p><h2 id="h-frameworks">{T(("三大框架", "Three frameworks"))}</h2></div></div>
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("Pi 不是一条产品线的三代。CLI 是轻量终端代理，Durable 是可嵌入运行时，Roam 是建在 Durable 与 Chord 上的自托管平台，并且不取代 CLI。", "Pi is not three generations of one product. The CLI is a lightweight terminal agent, Durable is an embeddable runtime, and Roam is the self-hosted platform built on Durable and Chord. Roam does not replace the CLI."))}</p>
{fw_cards}
</section>
<section class="sec L-agent" id="planes" aria-labelledby="h-planes">
<div class="sec-h"><div><p class="sec-k">Planes</p><h2 id="h-planes">{T(("两个阅读平面", "Two reading planes"))}</h2></div></div>
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("架构篇讲为什么，源码篇对照某一版代码看怎么写。版本切换只发生在源码篇。", "Architecture explains why; Source Reference shows how one snapshot is written. Version switching happens only inside Source."))}</p>
{diagram}
<div class="lobby-cards">
<div class="entry-card L-coding">
<span class="kicker">{T(("架构篇", "Architecture"))}</span>
<b>{T(("先懂为什么", "Understand why first"))}</b>
<p>{T(("版本无关的心智模型：三大框架、核心机制、演进线。不写源码行号。", "Version-independent mental models: the three frameworks, core mechanisms, and the evolution line. No source line numbers."))}</p>
{arch_pills}
<a class="go" href="{P}arch/index.html">{T(("打开架构篇 →", "Open Architecture →"))}</a>
</div>
<div class="entry-card L-agent">
<span class="kicker">{T(("源码篇", "Source Reference"))}</span>
<b>{T(("对照代码看怎么写", "Read how it is written"))}</b>
<p>{T(("按快照浏览包与应用。默认进入最新的 v1.10.0；也可以直接打开冻结的 v1.1.0。四条架构线把包分成共享底座、CLI 线、平台线、工程与评测。", "Browse packages and apps by snapshot. The default is the latest v1.10.0; the frozen v1.1.0 snapshot is one click away. Four architectural lines group the packages: Shared Base, CLI Line, Platform Line, and Engineering & Evals."))}</p>
{src_pills}
<a class="go" href="{C}index.html">{T(("打开源码篇 →", "Open Source →"))}</a>
</div>
</div>
</section>
<section class="sec L-ext" id="paths" aria-labelledby="h-paths">
<div class="sec-h"><div><p class="sec-k">Paths</p><h2 id="h-paths">{T(("按意图阅读", "Read by intent"))}</h2></div></div>
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("三条短路径对应三种来意：先建立全局，再改 CLI，或去做长驻 / 多用户平台。", "Three short paths match three reasons to visit: get the global picture, work on the CLI, or build a long-running / multi-user platform."))}</p>
{paths}
</section>
<section class="sec L-infra" id="timeline" aria-labelledby="h-timeline">
<div class="sec-h"><div><p class="sec-k">Timeline</p><h2 id="h-timeline">{T(("版本演进", "Version evolution"))}</h2></div></div>
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("从单机 CLI，到双运行时加 P4 平台，再到 Roam 公开 Alpha。源码快照停在 v1.10.0；v1.11.0 的改名写在架构演进线。", "From a single-machine CLI, to dual runtimes plus the P4 platform, to the Roam Public Alpha. Source snapshots stop at v1.10.0; the v1.11.0 rename is written on the architecture evolution page."))}</p>
{timeline}
</section>
<section class="sec L-ai" id="derived" aria-labelledby="h-derived">
<div class="sec-h"><div><p class="sec-k">Reading</p><h2 id="h-derived">{T(("衍生阅读", "Derived reading"))}</h2></div></div>
{derived}
</section>'''

    hero = f'''<section class="hero" id="top"><div class="wrap"><div>
<p class="kicker"><span>{T(("导读封面", "Guided cover"))}</span><span class="dot" aria-hidden="true"></span><span>{T(("版本无关入口", "Version-independent entry"))}</span></p>
<h1>{T(("图解 Pi Agent", "Pi Agent, Illustrated"), cls="h1")}</h1>
<p class="lead lede">{T(("六十秒看清 Pi：三条并行框架、两个阅读平面，以及从单机 CLI 到 Roam 的演进。先建立心智模型，再按快照对照源码。", "See Pi in sixty seconds: three parallel frameworks, two reading planes, and the path from a single-machine CLI to Roam. Build the mental model first, then read one source snapshot."))}</p>
<div class="cta"><a class="btn primary" href="{P}arch/index.html">{T(("架构篇", "Architecture"))} →</a><a class="btn" href="{C}index.html">{T(("源码篇 v1.10.0", "Source v1.10.0"))}</a><a class="btn" href="{P}blog/index.html">{T(("长文版", "Blog"))}</a><a class="btn" href="{P}slides.html">{T(("幻灯片", "Slides"))}</a></div>
<div class="stats" aria-label="Site facts">{stats}</div>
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
    B.page('index.html', (f'{B.SITE[0]} · 首页', f'{B.SITE[1]} · Home'),
           body, 'hub', None, hero=hero,
           body_attrs=f' class="home" data-moved="{B.esc(json.dumps(moved))}"',
           desc='Pi Agent, Illustrated: a guided editorial cover into Architecture and Source Reference.')
