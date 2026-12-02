#!/usr/bin/env python3
"""Baton(@baton.marketing) 인스타 이미지 생성기 (HTML -> headless Chrome -> JPEG 1080x1350).

디자인: 웹사이트 시안 A '백스테이지'와 한 세트.
- 블랙 #0E0E10, 아이보리 #F4F2EC, 라임 #D7FF3A, 오렌지 #FF6B3D
- 영문 Bricolage Grotesque + Instrument Serif 이탤릭, 한글 Pretendard
- 큰 글자, 짧은 카피, 유머 한 줄, 이모지 금지
사용: python3 build.py <posts.json> <OUTDIR>
posts.json = [{"id": "2026-12-08-1", "slides": [{"kind": "cover|text|cta", ...}]}]
"""
import json, os, re, sys, subprocess, pathlib, shutil, html
from PIL import Image

W, H = 1080, 1350
CHROME = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium") \
    or "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
BG, INK, MUTE, LIME, ORANGE, BG2 = "#0E0E10", "#F4F2EC", "#9B9AA3", "#D7FF3A", "#FF6B3D", "#17171B"

HEAD = f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700;12..96,800&family=Instrument+Serif:ital@0;1&display=block" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden}}
body{{background:{BG};color:{INK};font-family:Pretendard,sans-serif;position:relative;word-break:keep-all;letter-spacing:-.02em}}
.abs{{position:absolute}}
.disp{{font-family:'Bricolage Grotesque',Pretendard,sans-serif;font-weight:800;letter-spacing:-.045em}}
.ser{{font-family:'Instrument Serif',serif;font-style:italic;font-weight:400;letter-spacing:-.01em}}
.eb{{font-family:'Bricolage Grotesque';font-weight:700;font-size:28px;letter-spacing:.18em;text-transform:uppercase;color:{LIME}}}
.lime{{color:{LIME}}}
.bubble{{background:{ORANGE};color:{BG};font-weight:800;border-radius:30px 30px 6px 30px;padding:24px 30px;font-size:34px;line-height:1.3}}
</style></head><body>"""

LOGO = (f'<div class="abs" style="left:80px;top:72px;display:flex;align-items:center;gap:14px">'
        f'<svg width="46" height="46" viewBox="0 0 32 32"><line x1="6" y1="26" x2="27" y2="5" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<ellipse cx="7.6" cy="24.4" rx="3.6" ry="2.4" transform="rotate(-45 7.6 24.4)" fill="{LIME}"/></svg>'
        f'<span class="disp" style="font-size:40px">Baton</span></div>')


def foot(page=None, total=None):
    p = f'<span>{page:02d} / {total:02d}</span>' if page else '<span></span>'
    return (f'<div class="abs" style="left:80px;right:80px;bottom:64px;display:flex;justify-content:space-between;'
            f'color:{MUTE};font-size:26px;font-weight:600">{p}<span>@baton.marketing</span></div>')


def e(s):  # 줄바꿈(\n)은 <br>, *강조* 는 라임색
    s = html.escape(s).replace("\n", "<br>")
    parts = s.split("*")
    return "".join(f'<span class="lime">{x}</span>' if i % 2 else x for i, x in enumerate(parts))



HANGUL = re.compile("[\uac00-\ud7a3]")


def bi(s, ko_css):  # 영어가 메인: 한글 줄은 작고 흐리게
    return "".join(f'<span style="display:block;{ko_css}">{e(l)}</span>' if HANGUL.search(l)
                   else f'<span style="display:block">{e(l)}</span>' for l in s.split("\n"))


def cover(s, n, t):
    bub = f'<div class="abs bubble" style="right:80px;top:200px;transform:rotate(4deg);max-width:440px">{e(s["bubble"])}</div>' if s.get("bubble") else ""
    return (LOGO + bub +
            f'<div class="abs" style="left:80px;right:80px;bottom:200px">'
            f'<div class="eb">{e(s.get("eyebrow", ""))}</div>'
            f'<div class="disp" style="font-size:{s.get("size", 150)}px;line-height:.92;margin-top:30px">{e(s["title"])}</div>'
            f'<div style="font-size:40px;font-weight:600;margin-top:40px;line-height:1.35;color:{MUTE}">{e(s.get("ko", ""))}</div></div>'
            + foot(n, t))


def text(s, n, t):
    return (LOGO +
            f'<div class="abs" style="left:80px;right:80px;top:300px">'
            f'<div class="ser lime" style="font-size:150px;line-height:1">{e(s.get("num", ""))}</div>'
            f'<div style="font-size:92px;font-weight:800;line-height:1.18;margin-top:50px">{e(s["head"])}</div>'
            f'<div style="font-size:44px;line-height:1.55;color:{MUTE};margin-top:56px;font-weight:500">{bi(s.get("body", ""), "font-size:36px;margin-top:14px;opacity:.85")}</div></div>'
            + foot(n, t))


def cta(s, n, t):
    pg = f"{n:02d} / {t:02d}" if n else ""
    return (f'<div class="abs" style="inset:0;background:{LIME};color:{BG}"></div>'
            f'<div class="abs" style="left:80px;right:80px;top:300px;color:{BG}">'
            f'<div class="disp" style="font-size:170px;line-height:.9">{e(s.get("title", "Your cue."))}</div>'
            f'<div style="font-size:56px;font-weight:800;margin-top:50px;line-height:1.3">{bi(s["ko"], "font-size:38px;font-weight:600;margin-top:12px;opacity:.75")}</div>'
            f'<div style="font-size:38px;font-weight:600;margin-top:60px;display:inline-block;border:4px solid {BG};border-radius:999px;padding:20px 40px">'
            f'{html.escape(s.get("button", "DM @baton.marketing"))}</div></div>'
            f'<div class="abs" style="left:80px;right:80px;bottom:64px;display:flex;justify-content:space-between;color:{BG};font-size:26px;font-weight:700">'
            f'<span>{pg}</span><span>Baton · New York</span></div>')


KINDS = {"cover": cover, "text": text, "cta": cta}


def render(html_str, jpg, tmp):
    hp = tmp / (jpg.stem + ".html"); hp.write_text(HEAD + html_str + "</body></html>", encoding="utf-8")
    png = tmp / (jpg.stem + ".png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={W},{H + 200}",
                    "--virtual-time-budget=6000", f"--screenshot={png}", hp.as_uri()], check=True, capture_output=True)
    Image.open(png).convert("RGB").crop((0, 0, W, H)).save(jpg, "JPEG", quality=92)


def main():
    posts = json.load(open(sys.argv[1], encoding="utf-8"))
    out = pathlib.Path(sys.argv[2]).resolve(); tmp = out / "_html"; tmp.mkdir(parents=True, exist_ok=True)
    for p in posts:
        d = out / p["id"]; d.mkdir(parents=True, exist_ok=True)
        t = len(p["slides"])
        for i, s in enumerate(p["slides"], 1):
            jpg = d / (f'{p["id"]}-{i}.jpg' if t > 1 else f'{p["id"]}.jpg')
            render(KINDS[s["kind"]](s, i if t > 1 else None, t), jpg, tmp)
        if p.get("caption"):
            (d / "caption.txt").write_text(p["caption"], encoding="utf-8")
        print("built", p["id"], t, "slides")
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
