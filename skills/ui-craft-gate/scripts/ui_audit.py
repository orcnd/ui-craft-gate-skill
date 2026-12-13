#!/usr/bin/env python3
"""Deterministic UI slop audit for one HTML page (stdlib only).

Static checks (always): gradients, glow / coloured shadows, emoji in UI text, distinct accent hues,
font weights outside 400-600, letter-spaced uppercase labels, exclamation marks and hype words in copy,
looping or overshooting motion.
Live checks (--live, needs the agent-browser CLI): horizontal overflow at 390 px and tap targets under 44 px.
Screenshots (--shots DIR, needs agent-browser): full-page PNGs at 1440, 1024, 768 and 390 px.

Usage:
  ui_audit.py page.html                      static report
  ui_audit.py page.html --live --shots shots  static + live + screenshots
  ui_audit.py http://127.0.0.1:8000/ --live   also works on a served URL
  add --json for machine-readable output. Exit code 1 if any check misses its target.

The agent-browser session and retry pattern follows page_check.sh from orcnd/orc-stack-skill.
"""
import argparse, colorsys, json, os, re, subprocess, sys, time, urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

HYPE = ["unlock", "the power of", "revolutionary", "revolutionize", "seamless", "seamlessly", "supercharge",
        "effortless", "effortlessly", "game-changer", "game changer", "next-level", "next level", "cutting-edge",
        "leverage", "robust", "elevate", "unleash", "blazing", "world-class", "transform your", "magic",
        "skyrocket", "10x", "ultimate", "harness", "empower", "reimagine", "state-of-the-art", "next-gen",
        "game-changing", "unparalleled", "the future of"]
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-⛿⭐⭕✅✊✋✨❌❎"
                   "❓-❕❗➕-➗➰➿️]")
NAMED = {"red": "#ff0000", "blue": "#0000ff", "green": "#008000", "purple": "#800080", "orange": "#ffa500",
         "pink": "#ffc0cb", "magenta": "#ff00ff", "fuchsia": "#ff00ff", "cyan": "#00ffff", "teal": "#008080",
         "violet": "#ee82ee", "indigo": "#4b0082", "yellow": "#ffff00", "gold": "#ffd700", "lime": "#00ff00",
         "crimson": "#dc143c", "coral": "#ff7f50", "tomato": "#ff6347", "royalblue": "#4169e1",
         "dodgerblue": "#1e90ff", "deeppink": "#ff1493", "hotpink": "#ff69b4", "orchid": "#da70d6"}
COLOR_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)|\b(?:" + "|".join(NAMED) + r")\b", re.I)
WIDTHS = [(1440, 900), (1024, 768), (768, 1024), (390, 844)]


# ---------- input ----------
class Page(HTMLParser):
    SKIP = {"script", "style", "head", "noscript", "template"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.css, self.links, self.text, self.classes, self.attr_colors = [], [], [], [], []
        self.depth = 0  # inside skipped element
        self._in_style = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "style":
            self._in_style = True
        if tag == "link" and "stylesheet" in (a.get("rel") or "") and a.get("href"):
            self.links.append(a["href"])
        if a.get("style"):
            self.css.append("inline{" + a["style"] + "}")
        if a.get("class"):
            self.classes.append(a["class"])
        for k in ("fill", "stroke", "color", "stop-color"):
            if a.get(k):
                self.attr_colors.append(a[k])
        for k in ("alt", "aria-label", "placeholder", "title"):
            if a.get(k) and tag != "link":
                self.text.append(a[k])
        if tag == "input" and (a.get("type") or "") in ("submit", "button") and a.get("value"):
            self.text.append(a["value"])
        if tag in self.SKIP:
            self.depth += 1

    def handle_endtag(self, tag):
        if tag == "style":
            self._in_style = False
        if tag in self.SKIP and self.depth:
            self.depth -= 1

    def handle_data(self, data):
        if self._in_style:
            self.css.append(data)
        elif not self.depth and data.strip():
            self.text.append(data.strip())


def read(src, base=None):
    if re.match(r"https?://", src):
        with urllib.request.urlopen(src, timeout=15) as r:
            return r.read().decode("utf-8", "replace")
    return Path(src).read_text(encoding="utf-8", errors="replace")


def load(src):
    html = read(src)
    p = Page()
    p.feed(html)
    for href in p.links:
        if re.match(r"https?://", href) and not re.match(r"https?://", src):
            continue  # third-party CSS (fonts, CDNs) is not the page's own styling
        try:
            if re.match(r"https?://", src):
                p.css.append(read(urljoin(src, href)))
            else:
                p.css.append(read(str(Path(src).parent / href)))
        except Exception:
            pass
    css = re.sub(r"/\*.*?\*/", "", "\n".join(p.css), flags=re.S)
    return p, css


# ---------- colour helpers ----------
def parse_color(s):
    s = s.strip().lower()
    s = NAMED.get(s, s)
    try:
        if s.startswith("#"):
            h = s[1:]
            if len(h) in (3, 4):
                h = "".join(c * 2 for c in h[:3])
            r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
            return r / 255, g / 255, b / 255
        nums = [float(x.rstrip("%deg")) if x.rstrip("%deg") else 0 for x in re.split(r"[\s,/()]+", s.split("(", 1)[1]) if x and re.match(r"-?[\d.]", x)]
        if s.startswith("rgb"):
            parts = re.split(r"[\s,/]+", s.split("(", 1)[1].rstrip(")").strip())
            vals = []
            for x in parts[:3]:
                vals.append(float(x[:-1]) / 100 if x.endswith("%") else float(x) / 255)
            return tuple(vals)
        if s.startswith("hsl"):
            h, sat, l = nums[0] / 360, nums[1] / 100, nums[2] / 100
            return colorsys.hls_to_rgb(h % 1, l, sat)
    except Exception:
        return None
    return None


def chroma_hue(rgb):
    mx, mn = max(rgb), min(rgb)
    h, _, _ = colorsys.rgb_to_hls(*rgb)
    return mx - mn, h * 360


def chromatic(s, threshold=0.15):
    rgb = parse_color(s)
    return rgb is not None and chroma_hue(rgb)[0] >= threshold


def split_layers(v):
    out, depth, cur = [], 0, ""
    for ch in v:
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            out.append(cur); cur = ""
        else:
            cur += ch
    out.append(cur)
    return [x.strip() for x in out if x.strip()]


def rules(css):
    """Yield (selector, declarations) for every rule block, media queries flattened."""
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        yield m.group(1).strip(), m.group(2)


# ---------- checks ----------
def audit(src):
    p, css = load(src)
    text = "\n".join(p.text)
    classes = " ".join(p.classes)
    res = {}

    grads = re.findall(r"(?:repeating-)?(?:linear|radial|conic)-gradient\(", css)
    tw_grads = re.findall(r"\bbg-gradient-to-\w+|\bbg-(?:linear|radial|conic)-\w*", classes)
    res["gradients"] = {"value": len(grads) + len(tw_grads), "target": 0}

    shadow_hits = []
    for sel, decl in rules(css):
        for m in re.finditer(r"(box-shadow|text-shadow)\s*:\s*([^;]+)", decl):
            if m.group(2).strip() in ("none", "inherit", "initial"):
                continue
            for layer in split_layers(m.group(2)):
                cols = COLOR_RE.findall(layer)
                lengths = re.findall(r"(-?[\d.]+)(?:px|rem|em)?(?=\s|$)", COLOR_RE.sub("", layer).replace("inset", ""))
                nums = [float(x) for x in lengths]
                coloured = any(chromatic(c) for c in cols)
                glow = len(nums) >= 3 and nums[0] == 0 and nums[1] == 0 and nums[2] >= 8
                if coloured or glow:
                    shadow_hits.append(f"{sel[:50]} -> {layer[:60]} ({'coloured' if coloured else 'glow'})")
        for m in re.finditer(r"drop-shadow\(([^)]*\)?)\)", decl):
            if any(chromatic(c) for c in COLOR_RE.findall(m.group(1))):
                shadow_hits.append(f"{sel[:50]} -> drop-shadow (coloured)")
    res["glow_or_coloured_shadows"] = {"value": len(shadow_hits), "target": 0, "examples": shadow_hits[:8]}

    emo = EMOJI.findall(text)
    res["emoji_in_ui_text"] = {"value": len([e for e in emo if e != "️"]), "target": 0,
                               "examples": sorted(set(e for e in emo if e != "️"))[:12]}

    cols = COLOR_RE.findall(css) + [c for a in p.attr_colors for c in COLOR_RE.findall(a)]
    hues = []
    for c in cols:
        rgb = parse_color(c)
        if rgb is None:
            continue
        ch, h = chroma_hue(rgb)
        if ch >= 0.15:
            hues.append((round(h), c))
    clusters = []  # [(hue, [colours])]
    for h, c in sorted(hues):
        if clusters and (h - clusters[-1][0] <= 20):
            clusters[-1][1].append(c)
        else:
            clusters.append((h, [c]))
    if len(clusters) > 1 and (clusters[0][0] + 360 - clusters[-1][0]) <= 20:  # wrap red
        clusters[0][1].extend(clusters.pop()[1])
    res["accent_hues"] = {"value": len(clusters), "target": 2,
                          "note": "one accent preferred; a second hue only for a semantic state (error, success)",
                          "examples": [f"~{h}deg: {', '.join(sorted(set(x.lower() for x in cs))[:4])}" for h, cs in clusters]}

    weights = []
    for sel, decl in rules(css):
        for m in re.finditer(r"font-weight\s*:\s*([^;]+)", decl):
            v = m.group(1).strip().lower()
            n = {"bold": 700, "bolder": 800, "normal": 400, "lighter": 300}.get(v, None)
            if n is None and re.match(r"^\d+$", v):
                n = int(v)
            if n is not None and not 400 <= n <= 600:
                weights.append(f"{sel[:50]}: {v}")
        for m in re.finditer(r"(?<![-\w])font\s*:\s*([^;]+)", decl):
            w = re.search(r"\b([1-9]00|bold|bolder)\b", m.group(1))
            if w and w.group(1) not in ("400", "500", "600"):
                weights.append(f"{sel[:50]}: font shorthand {w.group(1)}")
    tw = re.findall(r"\bfont-(?:thin|extralight|light|bold|extrabold|black)\b", classes)
    weights += [f"class {t}" for t in tw]
    res["font_weights_outside_400_600"] = {"value": len(weights), "target": 0, "examples": weights[:8]}

    tracked = []
    for sel, decl in rules(css):
        if re.search(r"text-transform\s*:\s*uppercase", decl):
            ls = re.search(r"letter-spacing\s*:\s*([^;]+)", decl)
            if ls and re.match(r"^\s*[\d.]+", ls.group(1)) and float(re.match(r"\s*([\d.]+)", ls.group(1)).group(1)) > 0:
                tracked.append(sel[:60])
    for cl in p.classes:
        if re.search(r"\buppercase\b", cl) and re.search(r"\btracking-(?:wide|wider|widest|\[)", cl):
            tracked.append("class " + cl[:60])
    res["tracked_uppercase_labels"] = {"value": len(tracked), "target": 0, "examples": tracked[:8]}

    excl = [t for t in p.text if "!" in t]
    low = text.lower()
    hype = sorted({w for w in HYPE if re.search(r"(?<![\w-])" + re.escape(w), low)})
    res["exclamation_marks"] = {"value": sum(t.count("!") for t in excl), "target": 0, "examples": [t[:70] for t in excl[:6]]}
    res["hype_words"] = {"value": len(hype), "target": 0, "examples": hype}

    loops, overshoot = [], []
    for sel, decl in rules(css):
        if re.search(r"animation(?:-iteration-count)?\s*:[^;]*\binfinite\b", decl):
            loops.append(sel[:60])
        for cb in re.findall(r"cubic-bezier\(([^)]*)\)", decl):
            try:
                y1, y2 = float(cb.split(",")[1]), float(cb.split(",")[3])
                if not (0 <= y1 <= 1 and 0 <= y2 <= 1):
                    overshoot.append(f"{sel[:50]}: cubic-bezier({cb.strip()})")
            except Exception:
                pass
    loops += [f"class {c}" for c in re.findall(r"\banimate-(?:bounce|pulse|ping|spin)\b", classes)]
    res["looping_or_bouncy_motion"] = {"value": len(loops) + len(overshoot), "target": 0,
                                       "note": "a loading spinner that stops when loading ends is fine; say so",
                                       "examples": (loops + overshoot)[:8]}
    return res


# ---------- live checks via agent-browser ----------
LIVE_JS = r"""(() => {
const cw = document.documentElement.clientWidth, sw = document.documentElement.scrollWidth;
const name = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).slice(0,2).join('.') : '');
const wide = [];
for (const e of document.body.querySelectorAll('*')) {
  const r = e.getBoundingClientRect();
  if (r.width && r.right > cw + 1 && !(e.parentElement && e.parentElement.getBoundingClientRect().right > cw + 1)) wide.push(name(e) + ' right=' + Math.round(r.right) + 'px');
}
const small = [];
let total = 0;
for (const e of document.querySelectorAll('a[href], button, input:not([type=hidden]), select, textarea, [role=button], [onclick]')) {
  const r = e.getBoundingClientRect(), st = getComputedStyle(e);
  if (!r.width || !r.height || st.visibility === 'hidden') continue;
  if (e.tagName === 'A' && st.display === 'inline' && e.closest('p')) continue;  // inline text links are exempt
  total++;
  if (r.width < 44 || r.height < 44) small.push(name(e) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height) + ' "' + (e.innerText || e.value || '').trim().slice(0, 24) + '"');
}
const rgb = c => { const m = c.match(/[\d.]+/g); return m ? m.map(Number) : null; };
const lum = a => { const f = v => { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(a[0]) + 0.7152 * f(a[1]) + 0.0722 * f(a[2]); };
const bgOf = e => { for (let n = e; n; n = n.parentElement) { const b = rgb(getComputedStyle(n).backgroundColor); if (b && (b.length < 4 || b[3] > 0.5)) return b; if (getComputedStyle(n).backgroundImage !== 'none') return null; } return [255, 255, 255]; };
const low = []; let texts = 0;
for (const e of document.body.querySelectorAll('*')) {
  if (![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
  const st = getComputedStyle(e), r = e.getBoundingClientRect();
  if (!r.width || st.visibility === 'hidden' || st.color === 'rgba(0, 0, 0, 0)') continue;
  const bg = bgOf(e), fg = rgb(st.color); if (!bg || !fg) continue;
  texts++;
  const L1 = lum(fg), L2 = lum(bg), ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
  const size = parseFloat(st.fontSize), large = size >= 24 || (size >= 18.6 && Number(st.fontWeight) >= 600);
  if (ratio < (large ? 3 : 4.5)) low.push(name(e) + ' ' + ratio.toFixed(2) + ':1 ' + st.color + ' on rgb(' + bg.slice(0,3).join(',') + ') "' + e.textContent.trim().slice(0, 24) + '"');
}
return {clientWidth: cw, scrollWidth: sw, overflowing: wide.slice(0, 6), tapTotal: total, small: small, lowContrast: low, texts: texts};
})()"""


def ab(session, *args, check=True):
    return subprocess.run(["agent-browser", "--session", session, *args], capture_output=True, text=True, timeout=60)


def live(src, shots_dir, do_live):
    from shutil import which
    if not which("agent-browser"):
        return {"error": "agent-browser not found: npm i -g agent-browser && agent-browser install"}
    url = src if re.match(r"https?://|file://", src) else "file://" + str(Path(src).resolve())
    session = f"uiaudit-{os.getpid()}"
    for _ in range(3):
        if ab(session, "open", url).returncode == 0:
            ab(session, "wait", "--load", "load")
            break
        time.sleep(2)
    else:
        return {"error": f"could not open {url}"}
    out = {"shots": []}
    try:
        if shots_dir:
            Path(shots_dir).mkdir(parents=True, exist_ok=True)
            for w, h in WIDTHS:
                ab(session, "set", "viewport", str(w), str(h))
                time.sleep(0.3)
                f = str(Path(shots_dir) / f"w{w}.png")
                ab(session, "screenshot", "--full", f)
                out["shots"].append(f)
        if do_live:
            ab(session, "set", "viewport", "390", "844")
            time.sleep(0.3)
            data = None
            for _ in range(3):  # a page that is still loading reports no elements; try again
                r = ab(session, "eval", LIVE_JS)
                try:
                    data = json.loads(r.stdout.strip())
                except Exception:
                    data = None
                if data and (data["tapTotal"] or data["texts"]):
                    break
                time.sleep(1)
            if not data:
                return {**out, "error": "eval failed: " + (r.stdout + r.stderr)[-300:]}
            out["overflow_390"] = {"value": max(0, data["scrollWidth"] - data["clientWidth"]), "target": 0,
                                   "note": "px of horizontal scroll at 390 wide", "examples": data["overflowing"]}
            out["tap_targets_under_44"] = {"value": len(data["small"]), "target": 0,
                                           "note": f"of {data['tapTotal']} interactive elements at 390 wide",
                                           "examples": data["small"][:8]}
            out["text_contrast_below_aa"] = {"value": len(data["lowContrast"]), "target": 0,
                                             "note": f"of {data['texts']} text elements; 4.5:1, or 3:1 for large text; text on images or gradients skipped",
                                             "examples": data["lowContrast"][:8]}
    finally:
        ab(session, "close")
    return out


# ---------- product kept intact ----------
class Outline(HTMLParser):
    """Collect section ids, headings and the facts (numbers, prices) a restyle must keep."""
    HEAD = {"h1", "h2", "h3", "h4", "summary", "th", "cite", "button", "a", "li"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.items, self.stack, self.skip = [], [], [], 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "head"):
            self.skip += 1
        if tag in ("section", "header", "footer", "nav", "main", "article") and a.get("id"):
            self.ids.append(a["id"])
        if tag in self.HEAD:
            self.stack.append([tag, ""])

    def handle_endtag(self, tag):
        if tag in ("script", "style", "head") and self.skip:
            self.skip -= 1
        if self.stack and self.stack[-1][0] == tag:
            t, txt = self.stack.pop()
            txt = re.sub(r"\s+", " ", txt).strip()
            if txt:
                self.items.append((t, txt))

    def handle_data(self, d):
        if not self.skip:
            for frame in self.stack:
                frame[1] += d


def outline(src):
    o = Outline()
    o.feed(read(src))
    text = " ".join(t for _, t in o.items)
    facts = set(re.findall(r"[$€£]\s?\d[\d.,]*|\b\d+(?:[.,]\d+)?%?", text))
    norm = lambda t: re.sub(r"[^a-z0-9 ]", "", EMOJI.sub("", t.lower())).strip()
    return o.ids, [(t, norm(x), x) for t, x in o.items], facts


def compare(orig, new):
    ids0, items0, facts0 = outline(orig)
    ids1, items1, facts1 = outline(new)
    full_new = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", read(new)))
    lost_ids = [i for i in ids0 if i not in ids1]
    order_ok = [i for i in ids1 if i in ids0] == [i for i in ids0 if i in ids1]
    lost_facts = sorted(f for f in facts0 if f not in facts1 and f not in full_new)
    new_norm = {n for _, n, _ in items1}
    reworded = [f"{t}: {x[:50]}" for t, n, x in items0 if n and n not in new_norm]
    problems = [f"section id gone: {i}" for i in lost_ids] + [f"fact gone: {f}" for f in lost_facts]
    if not order_ok:
        problems.append("section order changed: " + " > ".join(ids1))
    return {"value": len(problems), "target": 0,
            "note": f"{len(reworded)} headings/labels/list items reworded or removed: check each was a rewording, not a removal",
            "examples": problems + ["reworded? " + r for r in reworded[:12]]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page", help="HTML file path or http(s) URL")
    ap.add_argument("--live", action="store_true", help="also check overflow and tap targets at 390 px (agent-browser)")
    ap.add_argument("--shots", metavar="DIR", help="save full-page screenshots at 1440/1024/768/390 into DIR")
    ap.add_argument("--compare", metavar="ORIGINAL", help="original page: report sections, headings and facts that went missing")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = audit(a.page)
    if a.compare:
        res["content_lost_vs_original"] = compare(a.compare, a.page)
    extra = live(a.page, a.shots, a.live) if (a.live or a.shots) else {}
    shots = extra.pop("shots", [])
    err = extra.pop("error", None)
    res.update(extra)
    failed = [k for k, v in res.items() if v["value"] > v["target"]]
    if a.json:
        print(json.dumps({"page": a.page, "checks": res, "failed": failed, "screenshots": shots, "live_error": err}, indent=2))
    else:
        print(f"ui_audit: {a.page}")
        for k, v in res.items():
            mark = "ok  " if v["value"] <= v["target"] else "FAIL"
            print(f"  {mark} {k:30} {v['value']:>4}  (target <= {v['target']})" + (f"  {v['note']}" if v.get("note") else ""))
            for ex in v.get("examples", []) if (v["value"] > v["target"] or k == "content_lost_vs_original") else []:
                print(f"         - {ex}")
        if not (a.live or a.shots):
            print("  (live checks skipped: add --live for overflow at 390 px and tap targets)")
        if err:
            print(f"  live checks not run: {err}")
        for s in shots:
            print(f"  screenshot: {s}")
        print("RESULT:", "PASS" if not failed else "FAIL (" + ", ".join(failed) + ")")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
