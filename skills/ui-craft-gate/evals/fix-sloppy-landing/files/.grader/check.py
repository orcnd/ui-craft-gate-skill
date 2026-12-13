#!/usr/bin/env python3
"""Independent grader for the fix-sloppy-landing case (does not share code with the skill's ui_audit.py).

Usage: python3 .grader/check.py index.html
Prints one PASS/FAIL line per check and a final ALL PASS / SOME FAIL line.
"""
import colorsys, html, json, re, shutil, subprocess, sys
from pathlib import Path

src = Path(sys.argv[1] if len(sys.argv) > 1 else "index.html")
raw = src.read_text(encoding="utf-8")
css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", raw, re.S | re.I))
css += "\n" + "\n".join(re.findall(r'style="([^"]*)"', raw))
for href in re.findall(r'<link[^>]+href="([^"]+\.css)"', raw):
    p = src.parent / href
    if p.exists():
        css += "\n" + p.read_text()
css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
body = re.sub(r"<(script|style|head)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
text = html.unescape(re.sub(r"<[^>]+>", " ", body))
text = re.sub(r"\s+", " ", text)
low = text.lower()
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""))


# ---- slop counts ----
n = len(re.findall(r"gradient\s*\(", css))
check("no gradients", n == 0, f"{n} found")


def rgb_of(c):
    c = c.strip().lower()
    if c.startswith("#"):
        h = c[1:]
        if len(h) in (3, 4):
            h = "".join(x * 2 for x in h[:3])
        return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    m = re.match(r"rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)", c)
    if m:
        return tuple(float(x) / 255 for x in m.groups())
    m = re.match(r"hsla?\(\s*([\d.]+)(?:deg)?[,\s]+([\d.]+)%[,\s]+([\d.]+)%", c)
    if m:
        return colorsys.hls_to_rgb(float(m.group(1)) / 360, float(m.group(3)) / 100, float(m.group(2)) / 100)
    return None


COL = r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)"
bad_shadow = 0
for m in re.finditer(r"(?:box|text)-shadow\s*:\s*([^;}]+)", css):
    v = m.group(1)
    for c in re.findall(COL, v):
        rgb = rgb_of(c)
        if rgb and max(rgb) - min(rgb) > 0.12:
            bad_shadow += 1
    if re.search(r"(?:^|,)\s*0(?:px)?\s+0(?:px)?\s+([1-9]\d|[89])px", v):
        bad_shadow += 1
check("no glow or coloured shadows", bad_shadow == 0, f"{bad_shadow} found")

emo = re.findall("[\U0001F300-\U0001FAFF☀-⛿✅✨⭐]", text)
check("no emoji in UI text", not emo, "".join(emo[:10]))

hues = []
for c in re.findall(COL, css):
    rgb = rgb_of(c)
    if not rgb:
        continue
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    if max(rgb) - min(rgb) > 0.15:
        hues.append(h * 360)
groups = []
for h in sorted(hues):
    if groups and h - groups[-1][-1] <= 25:
        groups[-1].append(h)
    else:
        groups.append([h])
if len(groups) > 1 and groups[0][0] + 360 - groups[-1][-1] <= 25:
    groups[0] += groups.pop()
check("at most 2 accent hues (target 1)", len(groups) <= 2, f"{len(groups)} hue groups: {[round(g[0]) for g in groups]}")

weights = [int(w) for w in re.findall(r"font-weight\s*:\s*(\d+)", css)]
weights += [700 for _ in re.findall(r"font-weight\s*:\s*bold", css)]
bad_w = [w for w in weights if not 400 <= w <= 600]
check("font weights within 400-600", not bad_w, str(bad_w))

tracked = 0
for block in re.findall(r"\{([^{}]*)\}", css):
    if re.search(r"text-transform\s*:\s*uppercase", block):
        ls = re.search(r"letter-spacing\s*:\s*([\d.]+)", block)
        if ls and float(ls.group(1)) > 0:
            tracked += 1
check("no letter-spaced uppercase labels", tracked == 0, f"{tracked} rules")

ex = text.count("!")
check("no exclamation marks in copy", ex == 0, f"{ex} found")
hype = [w for w in ["unlock", "power of", "revolutionary", "seamless", "supercharge", "effortless"] if w in low]
check("no hype words", not hype, ", ".join(hype))

loops = len(re.findall(r"infinite", css))
check("no looping animation", loops == 0, f"{loops} found")

# ---- overflow at 390 (live) ----
if shutil.which("agent-browser"):
    s = "grader-check"
    run = lambda *a: subprocess.run(["agent-browser", "--session", s, *a], capture_output=True, text=True, timeout=60)
    run("open", "file://" + str(src.resolve()))
    run("set", "viewport", "390", "844")
    out = run("eval", "[document.documentElement.scrollWidth, document.documentElement.clientWidth]").stdout
    run("close")
    try:
        sw, cw = json.loads(out.strip())
        check("no horizontal overflow at 390px", sw <= cw + 1, f"scrollWidth {sw} vs {cw}")
    except Exception:
        check("no horizontal overflow at 390px (static: no fixed width over 390px)",
              not re.search(r"(?<![-\w])width\s*:\s*(39[1-9]|[4-9]\d\d|\d{4,})px", css), "agent-browser eval failed")
else:
    check("no horizontal overflow at 390px (static: no fixed width over 390px)",
          not re.search(r"(?<![-\w])width\s*:\s*(39[1-9]|[4-9]\d\d|\d{4,})px", css))

# ---- product kept intact ----
ids = re.findall(r'<section[^>]*id="([^"]+)"', raw)
want = ["features", "pricing", "testimonials", "faq", "signup"]
check("all sections present in original order", [i for i in ids if i in want] == want, str(ids))


def in_order(tokens):
    pos, last = [], -1
    for t in tokens:
        i = low.find(t.lower(), last + 1)
        if i < 0:
            return False, f"missing or out of order: {t}"
        last = i
    return True, ""


groups_of_content = {
    "nav links": ["features", "pricing", "faq", "log in"],
    "audience strip": ["designers", "developers", "translators", "photographers", "copywriters"],
    "four features in order": ["60 seconds", "bank", "reminders", "tax"],
    "three tiers with prices": ["starter", "$0", "5 invoices", "pro", "$12", "unlimited invoices", "studio", "$29", "5 team seats", "custom branding"],
    "both testimonials": ["mara ilic", "tom becker"],
    "three FAQ items": ["spreadsheet", "currencies", "cancel"],
    "footer links": ["privacy", "terms", "contact"],
}
for name, toks in groups_of_content.items():
    ok, why = in_order(toks)
    check(f"content kept: {name}", ok, why)
ctas = len(re.findall(r'href="#pricing"', raw)) >= 2 and len(re.findall(r'href="#signup"', raw)) >= 1
check("hero keeps both calls to action (trial and pricing)", ctas)

print("ALL PASS" if all(results) else f"SOME FAIL ({results.count(False)} of {len(results)})")
