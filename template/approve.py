#!/usr/bin/env python3
"""요셉 님이 채팅에서 "승인"한 게시물만 approved/<ID>/ 로 고정한다.

사용: python3 template/approve.py <draft 폴더> <post_at ISO, 뉴욕시각> [--action create_carousel_post|create_image_post|create_video_post|create_story]
예:  python3 template/approve.py drafts/2026-12-W2/2026-12-07-1 2026-12-07T20:00:00-05:00
결과: approved/<ID>/ 에 미디어 + caption.txt + manifest.json (sha256 고정, dispatch:true)
      커밋·푸시는 사람이(또는 로컬 세션이) 한다. 게시 담당 루틴은 dispatch:true 이고 sha256 이 맞는 것만 올린다.
"""
import hashlib, json, pathlib, shutil, sys

src = pathlib.Path(sys.argv[1]); post_at = sys.argv[2]
action = sys.argv[sys.argv.index("--action") + 1] if "--action" in sys.argv else None
root = pathlib.Path(__file__).resolve().parent.parent
pid = src.name; dst = root / "approved" / pid
if dst.exists():
    sys.exit(f"이미 승인됨: {dst} (승인본은 바꾸지 않는다. 고치려면 새 ID로)")
media = sorted([p for p in src.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".mp4", ".mov")])
if not media:
    sys.exit("미디어 없음")
videos = [m for m in media if m.suffix.lower() in (".mp4", ".mov")]
if not action:
    action = "create_carousel_post" if len(media) > 1 else ("create_video_post" if videos else "create_image_post")
dst.mkdir(parents=True)
sha = lambda b: hashlib.sha256(b).hexdigest()
items = []
for m in media:
    shutil.copy(m, dst / m.name)
    items.append({"path": f"approved/{pid}/{m.name}", "type": "video" if m in videos else "image", "sha256": sha(m.read_bytes())})
manifest = {"id": pid, "account": "baton.marketing", "post_at": post_at, "action": action, "dispatch": True, "media": items}
cap = src / "caption.txt"
if cap.exists() and action != "create_story":
    shutil.copy(cap, dst / "caption.txt")
    manifest["caption_file"] = f"approved/{pid}/caption.txt"
    manifest["caption_sha256"] = sha(cap.read_bytes())
(dst / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(manifest, ensure_ascii=False, indent=2))
