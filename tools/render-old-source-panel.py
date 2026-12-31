from pathlib import Path
import hashlib, json, subprocess, argparse, math

# Only these verified sources have the approved old studio geometry.
PROFILES = {
    "0110de61e302ade043802b95231803934551611519a6caf3aa857e332061dda3": (35, "b96bcb7e3c0f785bef9f161b2c3d3c9460845d1c29055c26b876fe0b08dc828c", 15.0),
    "26fee49304ab66019c3fec8a480f60d59c635a2584531c6f5fe51a6ae9479485": (44, "df3ad34d18ff1cda93e228fb69c71f2a76dc6a848eca5dd0688fb1bfc540ec06", 15.0),
}
PROFILE_NAME = "old-studio-bust-v1"

def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def panel_filter(role, width=900, height=632):
    if role not in ("Host", "Guest"):
        raise ValueError("Single verified role required; review other turns manually")
    if (width, height) not in ((900, 632), (920, 646)):
        raise ValueError("Unsupported panel aperture")
    x = 0 if role == "Host" else 1110
    return ("drawbox=x=530:y=280:w=820:h=270:color=0x768887:t=fill,"
            f"crop=810:568:{x}:224,scale={width}:{height}:flags=lanczos,setsar=1")

def verify(source, manifest, turn):
    sha = digest(source)
    if sha not in PROFILES:
        raise ValueError("Unknown source layout: inspect and register explicitly; no automatic cropping")
    episode, expected_manifest, offset = PROFILES[sha]
    if digest(manifest) != expected_manifest:
        raise ValueError("Manifest binding mismatch")
    info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(source)]))
    videos = [v for v in info["streams"] if v["codec_type"] == "video"]
    if len(videos) != 1 or (videos[0]["width"], videos[0]["height"]) != (1920, 1080) or videos[0].get("sample_aspect_ratio", "1:1") not in ("1:1", "N/A"):
        raise ValueError("Unexpected source geometry")
    if any(x.get("rotation", 0) for x in videos[0].get("side_data_list", [])):
        raise ValueError("Unexpected source rotation")
    m = json.loads(Path(manifest).read_text(encoding="utf-8-sig"))
    ts = [t for tr in m["tracks"] if tr.get("type") == "voice" for t in tr.get("turns", []) if t["index"] == turn]
    if len(ts) != 1:
        raise ValueError("Missing or ambiguous canonical turn")
    t = ts[0]
    start, duration = float(t["startTime"])+offset, float(t["duration"])
    if not math.isfinite(start) or not math.isfinite(duration) or start < 0 or duration <= 0 or start+duration > float(info["format"]["duration"])+.04:
        raise ValueError("Invalid verified range")
    panel_filter(t["role"])
    return {"profile":PROFILE_NAME, "episode":episode, "sourceSha256":sha, "manifestSha256":expected_manifest, "turn":turn, "role":t["role"], "start":start, "duration":duration}

def render(source, manifest, turn, output, aperture=(900,632)):
    data = verify(source, manifest, turn)
    output = Path(output)
    receipt = output.with_suffix(".panel.json")
    if output.exists() or receipt.exists() or output.suffix.lower() != ".mp4":
        raise ValueError("Use a new MP4/receipt destination")
    if Path(source).resolve() == output.resolve():
        raise ValueError("Never overwrite the source")
    vf = panel_filter(data["role"], *aperture)
    subprocess.run(["ffmpeg","-nostdin","-v","error","-n","-ss",str(data["start"]),"-i",str(source),"-t",str(data["duration"]),"-an","-vf",vf,"-c:v","libx264","-threads","2","-pix_fmt","yuv420p","-r","30",str(output)],check=True)
    if digest(source) != data["sourceSha256"] or digest(manifest) != data["manifestSha256"]:
        raise ValueError("Source changed during panel render; discard this unverified output")
    data.update({"width":aperture[0],"height":aperture[1],"videoOnly":True,"outputSha256":digest(output)})
    receipt.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    return data

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Build a verified old-studio source panel for new Shorts. No publishing or audio changes.")
    p.add_argument("source",type=Path)
    p.add_argument("manifest",type=Path)
    p.add_argument("turn",type=int)
    p.add_argument("output",type=Path)
    p.add_argument("--wide-aperture",action="store_true",help="920x646 panel")
    a = p.parse_args()
    print(json.dumps(render(a.source,a.manifest,a.turn,a.output,(920,646) if a.wide_aperture else (900,632)),ensure_ascii=False))
