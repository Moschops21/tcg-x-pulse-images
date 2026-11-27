#!/usr/bin/env python3
"""UK Pokémon TCG market carousel renderer, v2 (1080x1350 PNGs).

Usage: python3 render.py data.json OUTDIR

data.json:
{
 "edition": "Daily Pulse", "stem": "uk-pokemon-daily-2026-11-27", "date": "Fri 27 Nov 2026",
 "footer": "Data: PulseTCG · GBP market prices · Not financial advice",
 "cover": [{"tone": "up|down|warn|neutral", "text": "..."} x3],
 "slides": [
  {"kind": "news", "title": "In the", "accent": "news", "subtitle": "...",
   "items": [{"when": "Today", "source": "hotukdeals.com", "headline": "...", "impact": "...", "tone": "up|down|warn|neutral"}]},
  {"kind": "list", "title": "Top 5", "accent": "risers", "tone": "up", "subtitle": "...",
   "rows": [{"name","detail","grade","price","change","sales","spark":[numbers]}]},
  {"kind": "split", "title": "Sealed", "accent": "", "subtitle": "...", "up": [rows x3], "down": [rows x3]},
  {"kind": "watch", "title": "Market", "accent": "read", "subtitle": "...",
   "items": [{"tag","tone","name","why"}]}
 ]
}
"""
import json, sys, html, pathlib
from playwright.sync_api import sync_playwright

W, H = 1080, 1350
E = html.escape
TONE = {"up": "#34e08a", "down": "#ff5d6c", "warn": "#ffcb05", "neutral": "#7cc4ff"}

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;background:#060a18;color:#f5f7fb;font-family:'Inter Display','Inter',sans-serif;overflow:hidden;-webkit-font-smoothing:antialiased}
.s{position:relative;width:1080px;height:1350px;padding:70px 72px 0;overflow:hidden;
  background:
   radial-gradient(700px 520px at 105% -5%,rgba(255,203,5,.22),transparent 65%),
   radial-gradient(760px 600px at -10% 105%,var(--glow),transparent 65%),
   linear-gradient(160deg,#101a3f 0%,#0a1028 45%,#060a18 100%)}
.s:before{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.07) 1.4px,transparent 1.6px);background-size:30px 30px;
  -webkit-mask-image:linear-gradient(180deg,rgba(0,0,0,.9),rgba(0,0,0,.15) 70%);pointer-events:none}
.s:after{content:"";position:absolute;right:-180px;top:330px;width:620px;height:620px;border-radius:50%;
  border:2px solid rgba(255,255,255,.05);box-shadow:0 0 0 70px rgba(255,255,255,.018),0 0 0 140px rgba(255,255,255,.012);pointer-events:none}
.z{position:relative;z-index:1}
.hd{display:flex;justify-content:space-between;align-items:center}
.brand{display:flex;align-items:center;gap:18px}
.logo{width:96px;height:96px;border-radius:50%;background:#fff;box-shadow:0 0 0 3px rgba(255,255,255,.9),0 10px 34px rgba(0,0,0,.45),0 0 40px rgba(255,203,5,.18)}.logo img{width:100%;height:100%;display:block;border-radius:50%}
.bt{line-height:1.05}
.bt b{display:block;font-size:36px;letter-spacing:.14em;font-weight:900;text-transform:uppercase}
.bt span{display:block;font-size:18px;letter-spacing:.18em;color:#ffcb05;font-weight:700;text-transform:uppercase;margin-top:6px}
.pill{font-size:22px;font-weight:700;color:#c9d2e6;padding:12px 22px;border-radius:999px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12)}
.title{font-size:92px;font-weight:900;line-height:1;letter-spacing:-.035em;margin-top:52px}
.title em{font-style:normal;background:linear-gradient(90deg,var(--c1),var(--c2));-webkit-background-clip:text;color:transparent}
.sub{font-size:27px;color:#9aa6c4;margin-top:16px;font-weight:500}
.glass{background:linear-gradient(180deg,rgba(255,255,255,.075),rgba(255,255,255,.035));border:1px solid rgba(255,255,255,.11);border-radius:28px;box-shadow:0 10px 40px rgba(0,0,0,.25)}
.rows{margin-top:40px;display:flex;flex-direction:column;gap:16px}
.row{display:grid;grid-template-columns:68px 1fr 170px 200px;align-items:center;gap:22px;padding:22px 26px;position:relative;overflow:hidden}
.row:before{content:"";position:absolute;left:0;top:0;bottom:0;width:6px;background:var(--t)}
.rk{width:62px;height:62px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:900;color:#0a1028;background:#3a4563}
.rk.r1{background:linear-gradient(135deg,#fff1a6,#ffc107)}.rk.r2{background:linear-gradient(135deg,#f3f6fb,#aeb8c8)}.rk.r3{background:linear-gradient(135deg,#ffd0a1,#d9823b)}
.rk.r4,.rk.r5{color:#dfe5f2}
.nm{font-size:32px;font-weight:800;line-height:1.12;letter-spacing:-.01em}
.meta{display:flex;align-items:center;gap:10px;margin-top:10px;flex-wrap:wrap}
.dt{font-size:21px;color:#9aa6c4;font-weight:500}
.gr{font-size:18px;font-weight:800;letter-spacing:.06em;padding:5px 10px;border-radius:8px;text-transform:uppercase}
.gr.psa{color:#ff8a8a;background:rgba(255,93,108,.16)}.gr.ace{color:#c4a8ff;background:rgba(167,139,250,.18)}
.gr.cgc{color:#7cc4ff;background:rgba(124,196,255,.16)}.gr.raw{color:#c9d2e6;background:rgba(255,255,255,.1)}
.rt{text-align:right}
.chg{font-size:46px;font-weight:900;letter-spacing:-.02em;color:var(--t);line-height:1}
.chg small{font-size:26px;margin-right:4px}
.pr{font-size:22px;color:#dfe5f2;margin-top:10px;font-weight:700}
.pr span{color:#7f8bab;font-weight:500}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:40px}
.colh{display:flex;align-items:center;gap:12px;font-size:26px;font-weight:900;letter-spacing:.14em;text-transform:uppercase;margin-bottom:16px}
.colh i{width:40px;height:40px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:22px}
.tile{padding:26px 26px 24px;margin-bottom:18px;min-height:250px;position:relative;overflow:hidden}
.tile:before{content:"";position:absolute;left:0;right:0;top:0;height:6px;background:var(--t)}
.tile .nm{font-size:29px;min-height:66px}
.tile .chg{font-size:64px;margin-top:22px}
.tile .pr{margin-top:12px}
.news{margin-top:36px;display:flex;flex-direction:column;gap:16px}
.ni{padding:24px 28px;display:grid;grid-template-columns:150px 1fr;gap:24px}
.when{font-size:20px;font-weight:900;letter-spacing:.08em;text-transform:uppercase;color:#0a1028;background:#ffcb05;border-radius:12px;padding:10px 0;text-align:center;align-self:start}
.src{font-size:17px;color:#7f8bab;margin-top:10px;text-align:center;font-weight:600;word-break:break-word}
.nh{font-size:28px;font-weight:800;line-height:1.2}
.imp{display:flex;gap:12px;align-items:flex-start;margin-top:12px;font-size:22px;line-height:1.35;color:#b8c2da}
.imp b{flex:none;width:30px;height:30px;border-radius:9px;display:flex;align-items:center;justify-content:center;font-size:16px;margin-top:1px}
.wl{margin-top:40px;display:flex;flex-direction:column;gap:16px}
.wi{display:grid;grid-template-columns:76px 1fr;gap:22px;align-items:center;padding:24px 28px}
.ic{width:76px;height:76px;border-radius:22px;display:flex;align-items:center;justify-content:center}
.tag{display:inline-block;font-size:18px;font-weight:900;letter-spacing:.12em;text-transform:uppercase;padding:5px 12px;border-radius:8px;margin-bottom:10px}
.wy{font-size:22px;color:#a7b2cc;margin-top:6px;line-height:1.35}
.wi .nm{font-size:30px}
.ft{position:absolute;left:72px;right:72px;bottom:50px;display:flex;justify-content:space-between;align-items:center;font-size:20px;color:#7f8bab;z-index:1}
.dots{display:flex;gap:10px}.dots i{width:12px;height:12px;border-radius:50%;background:rgba(255,255,255,.18)}.dots i.on{background:#ffcb05;width:34px;border-radius:8px}
.cv .ed1{font-size:150px;font-weight:900;letter-spacing:-.045em;line-height:.9;margin-top:86px}
.cv .ed2{font-size:182px;font-weight:900;letter-spacing:-.05em;line-height:.9;background:linear-gradient(90deg,#fff1a6,#ffcb05 45%,#ff9f1a);-webkit-background-clip:text;color:transparent}
.ekg{position:absolute;left:0;right:0;top:300px;height:260px;z-index:0;opacity:.9}
.cvl{margin-top:70px;display:flex;flex-direction:column;gap:18px}
.cvi{display:grid;grid-template-columns:64px 1fr;gap:22px;align-items:center;padding:24px 28px}
.cvi .ic{width:64px;height:64px;border-radius:18px}
.cvi p{font-size:31px;font-weight:700;line-height:1.25}
.cv2 .ed{font-size:118px;font-weight:900;letter-spacing:-.045em;line-height:1;margin-top:40px}
.cv2 .ed em{font-style:normal;background:linear-gradient(90deg,#fff1a6,#ffcb05 45%,#ff9f1a);-webkit-background-clip:text;color:transparent}
.cv2 .ekg{top:160px;height:165px;opacity:.6}
.cv2 .news{margin-top:34px}
.cv2 .ni{padding:22px 26px}
.mv h3{display:flex;align-items:center;gap:12px;font-size:24px;font-weight:900;letter-spacing:.14em;text-transform:uppercase;margin:30px 0 14px}
.mv h3 i{width:36px;height:36px;border-radius:10px;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:18px}
.mv .rows{margin-top:0;gap:12px}
.mv .row{grid-template-columns:1fr 150px 190px;padding:18px 24px;gap:20px}
.mv .nm{font-size:29px}
.mv .meta{margin-top:8px}
.mv .chg{font-size:40px}
.mv .pr{font-size:20px;margin-top:8px}
.biglogo{position:absolute;left:50%;bottom:190px;width:290px;height:290px;margin-left:-145px;z-index:1;border-radius:50%;background:#fff;box-shadow:0 0 0 5px rgba(255,255,255,.92),0 0 0 14px rgba(255,203,5,.22),0 24px 70px rgba(0,0,0,.55),0 0 120px rgba(255,203,5,.18)}.biglogo img{width:100%;height:100%;display:block;border-radius:50%}
.bd{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:26px}
.bd>div{min-width:0}
.bd h3{display:flex;align-items:center;gap:12px;font-size:24px;font-weight:900;letter-spacing:.16em;text-transform:uppercase;margin:0 0 12px}
.bd h3 i{font-style:normal;font-size:16px;width:34px;height:34px;border-radius:9px;display:flex;align-items:center;justify-content:center}
.bro{display:grid;grid-template-columns:minmax(0,1fr) 104px 84px;grid-template-rows:auto auto;align-items:center;align-content:center;column-gap:10px;row-gap:2px;height:82px;padding:0 16px 0 22px;border-radius:18px;margin-bottom:10px;position:relative;overflow:hidden}
.bro:before{content:"";position:absolute;left:0;top:0;bottom:0;width:5px;background:var(--t)}
.bro .nm{grid-column:1/3;font-size:22px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;letter-spacing:-.01em}
.bro .l2{grid-column:1;grid-row:2;display:flex;align-items:center;gap:8px;margin-top:0;font-size:17px;color:#aab4cc;white-space:nowrap;overflow:hidden}
.bro .l2 b{color:#fff;font-weight:800}
.bro .gr{font-size:13px;padding:3px 7px;border-radius:6px}
.bro .sp{grid-column:2;grid-row:2;height:34px}.bro .sp svg{display:block}
.bro .chg{grid-column:3;grid-row:1/3;text-align:right;font-size:28px;font-weight:900;color:var(--t);letter-spacing:-.02em}
.bro .chg small{font-size:15px;margin-right:2px}
.swipe{position:absolute;right:72px;bottom:118px;z-index:1;font-size:24px;font-weight:900;letter-spacing:.1em;color:#0a1028;background:#ffcb05;padding:14px 26px;border-radius:999px;box-shadow:0 8px 30px rgba(255,203,5,.35)}
"""

import base64
_LOGO_PATH = pathlib.Path(__file__).with_name("logo.png")
LOGO = (f'<img src="data:image/png;base64,{base64.b64encode(_LOGO_PATH.read_bytes()).decode()}" alt="PBSTUK">'
        if _LOGO_PATH.exists() else '')
ICONS = {
    "up": '<path d="M8 22 L18 10 L28 22" />',
    "down": '<path d="M8 12 L18 24 L28 12" />',
    "warn": '<path d="M18 7 L18 21" /><circle cx="18" cy="28" r="1.6" fill="currentColor"/>',
    "neutral": '<path d="M11 9 L11 27" /><path d="M25 9 L25 27" />',
}


def icon(tone, size=36):
    c = TONE[tone]
    return (f'<div class="ic" style="background:{c}22;color:{c}"><svg width="{size}" height="{size}" viewBox="0 0 36 36" '
            f'fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">{ICONS[tone]}</svg></div>')


def pct(v):
    arrow = "▲" if v > 0 else "▼" if v < 0 else ""
    return f'<small>{arrow}</small>{abs(v):.0f}%'


def money(v):
    return f"£{v:,.0f}" if v >= 100 else f"£{v:,.2f}"


def spark(vals, color, w=170, h=60):
    vals = [v for v in (vals or []) if v and v > 0]
    if len(vals) < 2:
        return "<div></div>"
    lo, hi = min(vals), max(vals)
    rng = (hi - lo) or 1
    pts = [(i * (w - 8) / (len(vals) - 1) + 4, h - 6 - (v - lo) / rng * (h - 12)) for i, v in enumerate(vals)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"4,{h} " + line + f" {pts[-1][0]:.1f},{h}"
    gid = "g" + color.strip("#")
    lx, ly = pts[-1]
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{color}" stop-opacity=".35"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient></defs>'
            f'<polygon points="{area}" fill="url(#{gid})"/><polyline points="{line}" fill="none" stroke="{color}" stroke-width="3.5" '
            f'stroke-linejoin="round" stroke-linecap="round"/><circle cx="{lx:.1f}" cy="{ly:.1f}" r="5.5" fill="{color}"/></svg>')


def grade(g):
    if not g:
        return ""
    k = g.split()[0].lower()
    k = k if k in ("psa", "ace", "cgc") else "raw"
    return f'<span class="gr {k}">{E(g)}</span>'


def sales(r):
    return f' <span>· {r["sales"]} sold</span>' if r.get("sales") is not None else ""


HANDLE = "@PBSTUKTrends"


def footer_text(d):
    f = d.get("footer", "Data: PulseTCG · Not financial advice").replace(" · GBP", "")
    return f if HANDLE in f else f"{HANDLE} · {f}"


def head(d):
    return (f'<div class="hd z"><div class="brand"><div class="logo">{LOGO}</div><div class="bt"><b>PBSTUK</b>'
            f'<span>UK Pokémon TCG · Market {E(d["edition"].split()[-1])}</span></div></div><div class="pill">{E(d["date"])}</div></div>')


def frame(inner, d, n, total, glow, cls=""):
    dots = "".join(f'<i class="{"on" if i == n else ""}"></i>' for i in range(1, total + 1))
    return (f'<div class="s {cls}" style="--glow:{glow}">{head(d)}{inner}'
            f'<div class="ft"><div>{E(footer_text(d))}</div><div class="dots">{dots}</div></div></div>')


def title(s, c1, c2):
    acc = f' <em>{E(s["accent"])}</em>' if s.get("accent") else ""
    return (f'<div class="z" style="--c1:{c1};--c2:{c2}"><div class="title">{E(s["title"])}{acc}</div>'
            f'<div class="sub">{E(s.get("subtitle", ""))}</div></div>')


def build(d):
    total = len(d["slides"]) + 1
    first, *rest = d["edition"].split(" ", 1)
    ekg = ('<svg class="ekg" viewBox="0 0 1080 260" preserveAspectRatio="none"><defs><filter id="bl"><feGaussianBlur stdDeviation="6"/></filter></defs>'
           '<polyline points="0,150 600,150 650,150 690,90 730,220 790,20 840,170 880,150 1080,150" fill="none" stroke="#ffcb05" stroke-opacity=".55" stroke-width="10" filter="url(#bl)"/>'
           '<polyline points="0,150 600,150 650,150 690,90 730,220 790,20 840,170 880,150 1080,150" fill="none" stroke="#ffe680" stroke-opacity=".5" stroke-width="3"/></svg>')
    cov = "".join(f'<div class="cvi glass">{icon(c["tone"], 30)}<p>{E(c["text"])}</p></div>' for c in d.get("cover", []))
    if d.get("news"):
        items = "".join(
            f'<div class="ni glass"><div><div class="when">{E(it["when"])}</div><div class="src">{E(it["source"])}</div></div>'
            f'<div><div class="nh">{E(it["headline"])}</div><div class="imp"><b style="background:{TONE[it["tone"]]}22;color:{TONE[it["tone"]]}">'
            f'{"▲" if it["tone"] == "up" else "▼" if it["tone"] == "down" else "!" if it["tone"] == "warn" else "●"}</b><span>{E(it["impact"])}</span></div></div></div>'
            for it in d["news"])
        pages = [frame(f'{ekg}<div class="z"><div class="ed">{E(first)} <em>{E(rest[0] if rest else "")}</em></div>'
                       f'<div class="sub">{E(d.get("lead_sub", "What moved the UK market, and why"))}</div></div>'
                       f'<div class="news z">{items}</div>{("<div class=\"biglogo\">" + LOGO + "</div>") if LOGO else ""}<div class="swipe">SWIPE →</div>', d, 1, total, "rgba(124,196,255,.16)", "cv2")]
    else:
      pages = [frame(f'{ekg}<div class="z"><div class="ed1">{E(first)}</div><div class="ed2">{E(rest[0] if rest else "")}</div></div>'
                   f'<div class="cvl z">{cov}</div><div class="swipe">SWIPE →</div>', d, 1, total, "rgba(124,196,255,.16)", "cv")]
    for k, s in enumerate(d["slides"], start=2):
        if s["kind"] == "list":
            t = TONE[s["tone"]]
            c2 = "#9dffc9" if s["tone"] == "up" else "#ff9aa5"
            rows = "".join(
                f'<div class="row glass" style="--t:{t}"><div class="rk r{i}">{i}</div>'
                f'<div><div class="nm">{E(r["name"])}</div><div class="meta">{grade(r.get("grade"))}<span class="dt">{E(r.get("detail", ""))}</span></div></div>'
                f'{spark(r.get("spark"), t)}<div class="rt"><div class="chg">{pct(r["change"])}</div><div class="pr">{money(r["price"])}{sales(r)}</div></div></div>'
                for i, r in enumerate(s["rows"], 1))
            body = title(s, t, c2) + f'<div class="rows z">{rows}</div>'
            glow = f"{t}30"
        elif s["kind"] == "movers":
            def half(rows, tone, label, sym):
                t = TONE[tone]
                rr = "".join(
                    f'<div class="row glass" style="--t:{t}"><div><div class="nm">{E(r["name"])}</div><div class="meta">{grade(r.get("grade"))}<span class="dt">{E(r.get("detail", ""))}</span></div></div>'
                    f'{spark(r.get("spark"), t, 150, 54)}<div class="rt"><div class="chg">{pct(r["change"])}</div><div class="pr">{money(r["price"])}{sales(r)}</div></div></div>' for r in rows)
                return f'<h3 style="color:{t}"><i style="background:{t}22">{sym}</i>{label}</h3><div class="rows">{rr}</div>'
            body = title(s, "#ffe680", "#ffb800") + f'<div class="mv z">{half(s["up"], "up", "Rising", "▲")}{half(s["down"], "down", "Falling", "▼")}</div>'
            glow = "rgba(52,224,138,.14)"
        elif s["kind"] == "board":
            def bcol(rows, tone, label, sym):
                t = TONE[tone]
                rr = "".join(
                    f'<div class="bro glass" style="--t:{t}"><div class="nm">{E(r["name"])}</div>'
                    f'<div class="l2">{grade(r.get("grade"))}<b>{money(r["price"])}</b>'
                    f'{("<span>· " + str(r["sales"]) + " sold</span>") if r.get("sales") is not None else ""}</div>'
                    f'<div class="sp">{spark(r.get("spark"), t, 104, 34)}</div><div class="chg">{pct(r["change"])}</div></div>' for r in rows)
                return f'<div><h3 style="color:{t}"><i style="background:{t}22">{sym}</i>{label}</h3>{rr}</div>'
            body = title(s, "#ffe680", "#ffb800") + f'<div class="bd z">{bcol(s["up"], "up", "Rising", "▲")}{bcol(s["down"], "down", "Falling", "▼")}</div>'
            glow = "rgba(52,224,138,.14)"
        elif s["kind"] == "split":
            def col(rows, tone, label, sym):
                t = TONE[tone]
                tiles = "".join(f'<div class="tile glass" style="--t:{t}"><div class="nm">{E(r["name"])}</div>'
                                f'<div class="chg">{pct(r["change"])}</div><div class="pr">{money(r["price"])}{sales(r)}</div></div>' for r in rows)
                return (f'<div><div class="colh" style="color:{t}"><i style="background:{t}22">{sym}</i>{label}</div>{tiles}</div>')
            body = title(s, "#ffe680", "#ffb800") + f'<div class="cols z">{col(s["up"], "up", "Rising", "▲")}{col(s["down"], "down", "Falling", "▼")}</div>'
            glow = "rgba(255,93,108,.18)"
        elif s["kind"] == "news":
            items = "".join(
                f'<div class="ni glass"><div><div class="when">{E(it["when"])}</div><div class="src">{E(it["source"])}</div></div>'
                f'<div><div class="nh">{E(it["headline"])}</div><div class="imp"><b style="background:{TONE[it["tone"]]}22;color:{TONE[it["tone"]]}">'
                f'{"▲" if it["tone"] == "up" else "▼" if it["tone"] == "down" else "!" if it["tone"] == "warn" else "●"}</b><span>{E(it["impact"])}</span></div></div></div>'
                for it in s["items"])
            body = title(s, "#9fd6ff", "#7cc4ff") + f'<div class="news z">{items}</div>'
            glow = "rgba(124,196,255,.2)"
        else:
            items = "".join(
                f'<div class="wi glass">{icon(it["tone"])}<div><span class="tag" style="color:{TONE[it["tone"]]};background:{TONE[it["tone"]]}22">{E(it["tag"])}</span>'
                f'<div class="nm">{E(it["name"])}</div><div class="wy">{E(it["why"])}</div></div></div>' for it in s["items"])
            body = title(s, "#ffe680", "#ffb800") + f'<div class="wl z">{items}</div>'
            glow = "rgba(255,203,5,.14)"
        pages.append(frame(body, d, k, total, glow))
    return pages


def prep(d):
    """Board slides: add the line legend to the subtitle and list rows missing a 30/90-day price line."""
    missing = {}
    for k, sl in enumerate(d.get("slides", []), start=2):
        if sl.get("kind") != "board":
            continue
        rows = sl.get("up", []) + sl.get("down", [])
        miss = [r["name"] for r in rows if len([v for v in (r.get("spark") or []) if v]) < 2]
        if miss:
            missing[k] = miss
        n = max((len(r.get("spark") or []) for r in rows), default=0)
        legend = "line = 90 days" if n > 45 else ("line = 7 days" if n <= 10 else "line = 30 days")
        if "line =" not in sl.get("subtitle", ""):
            sl["subtitle"] = (sl.get("subtitle", "") + " · " + legend).strip(" ·")
    return missing


def main():
    d = json.loads(pathlib.Path(sys.argv[1]).read_text())
    missing = prep(d)
    out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    stem = d.get("stem", "slide")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for i, body in enumerate(build(d), 1):
            pg.set_content(f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>")
            pg.wait_for_timeout(200)
            over = pg.evaluate("""() => { const ft = document.querySelector('.ft').getBoundingClientRect().top;
              const sw = document.querySelector('.swipe'); const lim = sw ? sw.getBoundingClientRect().top : ft;
              return [...document.querySelectorAll('.glass')].some(e => e.getBoundingClientRect().bottom > lim - 14); }""")
            f = out / f"{stem}-{i:02d}.png"
            pg.screenshot(path=str(f), clip={"x": 0, "y": 0, "width": W, "height": H})
            status = "OVERFLOW" if over else ("NOSPARK " + ", ".join(missing[i]) if i in missing else "ok")
            print(f, status)
        b.close()


if __name__ == "__main__":
    main()
