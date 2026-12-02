#!/usr/bin/env python3
"""인스타 게시물 승인용 미리보기 페이지 생성기 (메누하·로즐린 공용, Baton판: 릴스 mp4 지원).

사용: python3 preview.py spec.json OUTDIR
spec.json = {"title": "로즐린 인스타 미리보기 · 2026-12 W1", "account": "roslynkmc", "name": "로즐린한인교회",
             "posts": [{"id","when","format","title","images":[로컬 jpg 경로...],"caption_file"(없으면 스토리)}]}
결과: OUTDIR/index.html + OUTDIR/img/*.jpg  → Artifact publish(file_path=index.html, files={"img/<f>": 경로})
"""
import json, sys, shutil, pathlib, html

spec = json.load(open(sys.argv[1], encoding="utf-8"))
out = pathlib.Path(sys.argv[2]); (out / "img").mkdir(parents=True, exist_ok=True)
acct = html.escape(spec["account"]); name = html.escape(spec.get("name", spec["account"]))
cards = []
for n, p in enumerate(spec["posts"], 1):
    imgs = []
    for src in p["images"]:
        dst = out / "img" / pathlib.Path(src).name; shutil.copy(src, dst); imgs.append(f"img/{dst.name}")
    story = "스토리" in p["format"] or "릴스" in p["format"]
    cap = open(p["caption_file"], encoding="utf-8").read() if p.get("caption_file") else ""
    slides = "".join((f'<figure class="sl"><video src="{s}" controls playsinline preload="metadata"></video></figure>' if s.lower().endswith((".mp4", ".mov")) else
                      f'<figure class="sl"><img src="{s}" alt="{html.escape(p["title"])} {i}/{len(imgs)}" loading="lazy"></figure>') for i, s in enumerate(imgs, 1))
    nav = (f'<div class="nav"><button type="button" class="pv" aria-label="이전">‹</button><span class="ct">1 / {len(imgs)}</span>'
           f'<button type="button" class="nx" aria-label="다음">›</button></div>') if len(imgs) > 1 else ""
    capbox = f'<p class="cap"><b>{acct}</b> {html.escape(cap)}</p>' if cap else '<p class="cap muted">스토리라서 캡션이 없습니다. 24시간 뒤 사라집니다.</p>'
    st = p.get("status")
    badge = f' <span class="badge {"ok" if st == "승인됨" else "wait"}">{html.escape(st)}</span>' if st else ""
    cards.append(f"""<article class="post" id="p{n}">
<div class="meta"><span class="no">{n}</span><div><div class="when">{html.escape(p['when'])}{badge}</div><div class="sub">{html.escape(p['format'])} · {html.escape(p['id'])}</div></div></div>
<div class="ig{' story' if story else ''}">
<div class="top"><span class="av">{html.escape(spec['account'][:1].upper())}</span><b>{acct}</b></div>
<div class="track">{slides}</div>{nav}
{capbox}</div>
<h2>{html.escape(p['title'])}</h2></article>""")

page = f"""<title>{html.escape(spec['title'])}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>
/* VOICE work: 승인 전에 실제 피드처럼 보는 검수 화면
   IDEA 인스타 앱 피드 그대로
   PICTURE 게시물 카드 자체(넘겨 보는 사진 + 캡션)
   COLOUR 흰/검정 바탕, 잉크, 인스타 파랑 하나
   TYPE 시스템 산세리프
   LAYOUT 노트북: 카드 2열 / 휴대폰: 1열 */
:root{{color-scheme:light dark;--bg:light-dark(#fafafa,#000);--card:light-dark(#fff,#121212);--ink:light-dark(#111,#f2f2f2);--mute:light-dark(#6b6b6b,#a8a8a8);--line:light-dark(#dbdbdb,#2a2a2a);--blue:#0095f6}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{background:var(--bg);color:var(--ink);font:15px/1.5 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Noto Sans KR",system-ui,sans-serif;overflow-x:clip;margin:0}}
header,main{{padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}}
header{{padding-block:28px 8px;max-width:1240px;margin:0 auto}}
h1{{font-size:clamp(26px,4vw,40px);line-height:1.1;letter-spacing:-.02em;margin:0 0 8px}}
header p{{margin:0;color:var(--mute);max-width:68ch}}
main{{max-width:1240px;margin:0 auto;padding-block:20px 60px;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,420px),1fr));gap:28px;align-items:start}}
.meta{{display:flex;gap:12px;align-items:center;margin-bottom:10px}}
.no{{width:32px;height:32px;border-radius:50%;background:var(--ink);color:var(--bg);display:grid;place-items:center;font-weight:700;flex:none}}
.when{{font-weight:700;font-size:17px}}.sub{{color:var(--mute);font-size:13px}}
.ig{{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
.top{{display:flex;align-items:center;gap:10px;padding:10px 12px;font-size:14px}}
.av{{width:30px;height:30px;border-radius:50%;background:linear-gradient(45deg,#f9a825,#e91e63,#7b1fa2);color:#fff;display:grid;place-items:center;font-size:13px;font-weight:700}}
.track{{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none}}
.track::-webkit-scrollbar{{display:none}}
.sl{{flex:0 0 100%;margin:0;scroll-snap-align:start;aspect-ratio:4/5;background:#000}}
.story .sl{{aspect-ratio:9/16}}
.sl img,.sl video{{width:100%;height:100%;object-fit:cover;display:block}}
.nav{{display:flex;justify-content:center;align-items:center;gap:14px;padding:8px}}
.nav button{{width:44px;height:44px;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--ink);font-size:22px;cursor:pointer}}
.nav button:hover{{border-color:var(--ink)}}
.ct{{font-variant-numeric:tabular-nums;color:var(--mute);font-size:13px;min-width:48px;text-align:center}}
.cap{{white-space:pre-wrap;overflow-wrap:anywhere;padding:4px 14px 16px;margin:0;font-size:14px}}
.muted{{color:var(--mute)}}
.badge{{font-size:12px;font-weight:700;padding:3px 9px;border-radius:999px;vertical-align:2px;margin-left:6px}}
.ok{{background:light-dark(#e3f4e8,#14331d);color:light-dark(#17692f,#7fd79a)}}
.wait{{background:light-dark(#fff1d6,#3a2c0c);color:light-dark(#8a5a00,#f4c869)}}
h2{{font-size:15px;font-weight:600;color:var(--mute);margin:10px 2px 0}}
footer{{max-width:1240px;margin:0 auto;padding:0 max(5vw,16px) 48px;color:var(--mute)}}
</style>
<header><h1>{html.escape(spec['title'])}</h1>
<p>{name} @{acct} · 게시물 {len(cards)}개. 사진은 옆으로 넘겨 보세요. 채팅에 “전부 승인” 또는 “3번 수정: …”처럼 남겨 주시면 승인한 것만 올립니다.</p></header>
<main>{''.join(cards)}</main>
<footer>승인 전에는 아무것도 게시되지 않습니다.</footer>
<script>{{
document.querySelectorAll('.ig').forEach(ig=>{{const t=ig.querySelector('.track'),c=ig.querySelector('.ct');if(!c)return;const n=t.children.length;
const at=()=>Math.round(t.scrollLeft/t.clientWidth);const go=d=>{{const i=Math.max(0,Math.min(n-1,at()+d));t.children[i].scrollIntoView({{behavior:'smooth',block:'nearest',inline:'start'}})}};
ig.querySelector('.pv').onclick=()=>go(-1);ig.querySelector('.nx').onclick=()=>go(1);
t.addEventListener('scroll',()=>{{c.textContent=(at()+1)+' / '+n}},{{passive:true}});
t.tabIndex=0;t.addEventListener('keydown',e=>{{if(e.key==='ArrowLeft'){{e.preventDefault();go(-1)}}if(e.key==='ArrowRight'){{e.preventDefault();go(1)}}}})}});
}}</script>
"""
(out / "index.html").write_text(page, encoding="utf-8")
print(json.dumps({"index": str(out / "index.html"), "files": {f"img/{p.name}": str(p) for p in sorted((out / 'img').iterdir())}}, ensure_ascii=False))
