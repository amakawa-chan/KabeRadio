"""Static, reviewed episode transcripts. Never publish an unverified script."""
import hashlib
import html
import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

CHANNEL_ID = "UCqypotA8XntTTIKTzp6DJfw"
KEY_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
VIDEO_RE = re.compile(r"[A-Za-z0-9_-]{11}")
CAST_RE = re.compile(r"\[CAST:\s*(Host|Guest)\s*=\s*([A-Za-z0-9_-]+)\s*\]")
TURN_RE = re.compile(r"###\s*(Host|Guest|Host\s*\+\s*Guest|Guest\s*\+\s*Host)\s*")
NAMES = {
    "amakawachan": "あまかわちゃん",
    "amakawachan-layered": "あまかわちゃん",
    "mobuko": "モブ子",
    "mobuko-v2": "モブ子",
    "mobumi": "モブ美",
    "mobumi-v2": "モブ美",
}


def parse_script(text):
    """Render ONLY main-script speaker turns, using subtitle instead of speech."""
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if line.strip() == "## 本編"]
    if len(starts) != 1:
        raise ValueError("expected exactly one main script")
    cast, turns = {}, []
    role, buf = None, []

    def finish():
        nonlocal role, buf
        if role is None:
            if any(line.strip() for line in buf):
                raise ValueError("unexpected content outside a speaker turn")
            buf = []
            return
        body = "\n".join(buf).strip()
        if body.startswith('~~~json'):
            raise ValueError("unrecognized fence")
        if body.startswith(chr(96)*3):
            fence = chr(96)*3
            framed = re.fullmatch(re.escape(fence) + r"json\s*\n([\s\S]+?)\n" + re.escape(fence), body)
            if not framed:
                raise ValueError("unrecognized JSON turn")
            obj = json.loads(framed[1])
            if not isinstance(obj, dict) or not isinstance(obj.get("subtitle"), str):
                raise ValueError("missing subtitle")
            body = obj["subtitle"].strip()
        elif any(line.lstrip().startswith(("#", "[", "{", "~~~", chr(96)*3, "<!--")) for line in buf if line.strip()):
            raise ValueError("unrecognized turn content")
        if not body:
            raise ValueError("empty speaker turn")
        if any(token in body for token in ("[CAST:", "<!--", chr(96)*3)):
            raise ValueError("internal syntax inside turn")
        roles = re.split(r"\s*\+\s*", role)
        if any(r not in cast for r in roles):
            raise ValueError("unknown speaker assignment")
        turns.append(("・".join(cast[r] for r in roles), body))
        role, buf = None, []

    for line in lines[starts[0] + 1:]:
        if re.match(r"^##\s+", line):
            break
        match = CAST_RE.fullmatch(line.strip())
        if match:
            finish()
            if match[2] not in NAMES:
                raise ValueError("unknown character")
            cast[match[1]] = NAMES[match[2]]
        elif (heading := TURN_RE.fullmatch(line.strip())):
            finish()
            role = heading[1]
        else:
            buf.append(line)
    finish()
    if not turns:
        raise ValueError("no speaker turns")
    return turns


def live_public_status(video_id, api_key=None):
    """oEmbed is NOT a public-vs-unlisted check. Verify Data API status."""
    api_key = api_key or os.environ.get("YT_PUBLIC_STATUS_API_KEY")
    if not api_key or not VIDEO_RE.fullmatch(video_id):
        return False
    query = urllib.parse.urlencode({"part": "snippet,status", "id": video_id, "key": api_key})
    try:
        with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/videos?" + query, timeout=15) as response:
            data = json.load(response)
        matching = [item for item in data.get("items", []) if item.get("id") == video_id]
        return len(matching) == 1 and matching[0].get("snippet", {}).get("channelId") == CHANNEL_ID and matching[0].get("status", {}).get("privacyStatus") == "public"
    except Exception:
        return False


def approved_transcript(root, entry, approval, oembed_status, now, status_check=live_public_status):
    """Check public state and reviewed canonical bytes BEFORE parsing the script."""
    if not isinstance(approval, dict):
        return None
    key = entry.get("episodeKey", "")
    if not isinstance(key, str) or not KEY_RE.fullmatch(key):
        return None
    ep = root / "episodes" / key
    pub = json.loads((ep / "publication.json").read_text(encoding="utf-8-sig"))
    yt = pub.get("youtube") or {}
    vid = yt.get("videoId", "")
    if not isinstance(vid, str) or not VIDEO_RE.fullmatch(vid):
        return None
    if approval.get("videoId") != vid or yt.get("actualPrivacy") != "public" or oembed_status is not True:
        return None
    if entry.get("youtubeUrl") != "https://www.youtube.com/watch?v=" + vid:
        return None
    if not approval.get("reviewedAt") or not approval.get("reviewEvidence"):
        return None
    if yt.get("publishAt"):
        from datetime import datetime
        try:
            if datetime.fromisoformat(yt["publishAt"].replace("Z", "+00:00")) > now:
                return None
        except (ValueError, TypeError):
            return None
    raw = (ep / "script.md").read_bytes()
    if approval.get("scriptSha256") != hashlib.sha256(raw).hexdigest():
        return None
    if approval.get("renderScriptSha256"):
        generation = pub.get("generation") or {}
        render_hash = approval["renderScriptSha256"]
        if (generation.get("sourceMatchesGitHub") is not True
                or generation.get("scriptSha256") != render_hash
                or generation.get("sourceSha256") != render_hash
                or hashlib.sha256(raw.rstrip(b"\r\n")).hexdigest() != render_hash
                or not generation.get("sha256")
                or generation.get("sha256") != yt.get("sha256")):
            return None
    if not status_check(vid):
        return None
    return parse_script(raw.decode("utf-8-sig"))


def make_page(entry, turns):
    esc = lambda s: html.escape(str(s), quote=True)
    title = esc(entry.get("title") or entry["episodeKey"])
    ep = entry.get("episodeNumber")
    label = esc(f"#{ep}" if ep else "壁ラジ")
    rows = "\n".join(f'<section class="turn"><h2>{esc(name)}</h2><p>{esc(dialogue)}</p></section>' for name, dialogue in turns)
    return f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><title>{title}｜壁ラジの台本</title>
<style>
:root{{color-scheme:dark;--ink:#f0f0de;--green:#9fcd8e;--panel:#131b14;--line:#344b37}}*{{box-sizing:border-box}}body{{margin:0;background:#080d09;color:var(--ink);font:17px/1.85 system-ui,sans-serif}}main{{max-width:780px;margin:auto;padding:24px 20px 64px}}header{{border-bottom:1px solid var(--line);margin-bottom:24px;padding-bottom:16px}}h1{{font-size:clamp(1.65rem,5vw,2.4rem);line-height:1.4;overflow-wrap:anywhere}}a{{color:var(--green);text-underline-offset:4px}}nav{{display:flex;gap:20px;flex-wrap:wrap}}.kicker{{font-size:.85rem;color:var(--green);letter-spacing:.1em}}.turn{{background:var(--panel);border:1px solid var(--line);padding:16px 18px;margin:0 0 10px;border-radius:8px;display:grid;grid-template-columns:8rem 1fr;gap:10px}}.turn h2{{font-size:.9rem;color:var(--green);margin:0;overflow-wrap:anywhere}}.turn p{{margin:0;white-space:pre-wrap;overflow-wrap:anywhere}}@media(max-width:520px){{.turn{{grid-template-columns:1fr;gap:3px;padding:13px 14px}}main{{padding:18px 14px 48px}}}}
</style></head><body><main><header><nav><a href="../../">← 放送局へ戻る</a><a href="{esc(entry["youtubeUrl"])}" rel="noopener noreferrer">YouTubeで聴く ↗</a></nav><p class="kicker">EPISODE {label} ／ 台本を読む</p><h1>{title}</h1><p>公開回の台詞（字幕表記）</p></header><article aria-label="台本">{rows}</article></main></body></html>
"""


def build_transcripts(root, entries, verdicts, now, status_check=live_public_status):
    """Only reviewed, unchanged, currently public scripts get generated HTML."""
    manifest_path = root / "site/tools/transcript-publications.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    pages = {}
    for entry in entries:
        key = entry.get("episodeKey")
        entry.pop("transcriptUrl", None)
        if key not in manifest:
            continue
        try:
            turns = approved_transcript(root, entry, manifest[key], verdicts.get(key), now, status_check)
            if turns:
                pages[key] = make_page(entry, turns)
                entry["transcriptUrl"] = f"transcripts/{key}/"
        except (ValueError, OSError, TypeError, KeyError, AttributeError):
            # Fail closed: no partial transcript and no content in logs.
            continue
    output = root / "site/transcripts"
    output.mkdir(parents=True, exist_ok=True)
    if output.is_symlink():
        raise ValueError("transcript output directory cannot be a symlink")
    # Only generated paths: delete stale pages even if current visibility is unknown.
    for previous in output.glob("*/index.html"):
        if previous.parent.is_symlink() or previous.is_symlink():
            raise ValueError("unexpected symlink in generated directory")
        if previous.parent.name not in pages:
            previous.unlink()
    for key, page in pages.items():
        path = output / key / "index.html"
        path.parent.mkdir(exist_ok=True)
        if path.parent.is_symlink() or path.is_symlink():
            raise ValueError("unexpected symlink in generated directory")
        path.write_text(page, encoding="utf-8")
    return len(pages)
