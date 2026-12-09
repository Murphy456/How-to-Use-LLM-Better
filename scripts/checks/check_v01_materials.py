"""检查实际视频、工程媒体、字幕时间和信号；不声称已经人工试听。"""
import datetime as _series_datetime
from zoneinfo import ZoneInfo as _SeriesZoneInfo
from course_checks import verify_unit
from pathlib import Path
import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / 'docs/verification/ai-collaboration-basics/series-regression'
REPORT_DIR.mkdir(parents=True, exist_ok=True)
CASE = ROOT / "courses/ai-collaboration-basics/materials/V01_烘焙店短视频"
EXPECTED = ["南风烘焙，冬日上新", "肉桂卷与原味司康", "12月5日至12月13日", "每日13:00后出炉", "门店自提", "详情请到店咨询"]


def run(*args):
    return subprocess.run(args, check=True, capture_output=True).stdout


def frames(value):
    if ":" not in value:
        return int(value)
    hours, minutes, seconds = map(float, value.split(":"))
    return round((hours * 3600 + minutes * 60 + seconds) * 25)


def check():
    errors = []
    script = (ROOT / "courses/ai-collaboration-basics/lessons/V01_短视频制作.md").read_text()
    verify_unit("V01", script, errors)
    tree = ET.parse(CASE / "bakery.kdenlive").getroot()
    profile = tree.find("profile")
    if tuple(profile.get(k) for k in ("width", "height", "frame_rate_num", "frame_rate_den")) != ("720", "1280", "25", "1"):
        errors.append("工程画幅或帧率不符")
    if tree.get("root"):
        errors.append("发布工程root应为空以按打开位置恢复媒体")
    resources = []
    for p in tree.iter("property"):
        if p.get("name") == "resource" and p.text != "black":
            file = Path(p.text)
            if file.is_absolute() or not (CASE / file).is_file():
                errors.append(f"工程媒体不可移植或缺失：{p.text}")
            resources.append(p.text)
    if len(resources) != 7 or len(set(resources)) != 7:
        errors.append("应包含六张画面与独立音乐")
    entries = tree.find("playlist[@id='playlist4']").findall("entry")
    if [e.get("producer") for e in entries] != [f"image{i}" for i in range(1, 7)] or any(frames(e.get("out")) - frames(e.get("in")) + 1 != 125 for e in entries):
        errors.append("六镜顺序或每镜125帧不符")
    audio_entry = tree.find("playlist[@id='playlist2']/entry")
    if audio_entry.get("producer") != "music" or frames(audio_entry.get("out")) - frames(audio_entry.get("in")) + 1 != 750:
        errors.append("音乐轨起止不符")
    ass = (CASE / "bakery.kdenlive.ass").read_text()
    dialogues = [l.split(",", 9) for l in ass.splitlines() if l.startswith("Dialogue:")]
    if [r[9] for r in dialogues] != EXPECTED or any(frames(r[1]) != i*125 or frames(r[2]) != (i+1)*125 for i,r in enumerate(dialogues)):
        errors.append("ASS文字或时间不符")
    srt = (CASE / "参考成果/字幕.srt").read_text()
    blocks = srt.strip().split("\n\n")
    if [x.splitlines()[-1] for x in blocks] != EXPECTED:
        errors.append("SRT与工程字幕不一致")
    before = (CASE / "参考成果/修改前_字幕.srt").read_text()
    if before.replace("15:00", "13:00") != srt:
        errors.append("字幕修订范围不符")
    media = []
    for name, count in (("bakery.mp4", 750), ("sample.mp4", 125)):
        file = CASE / "参考成果" / name
        meta = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(file)))
        video = next(x for x in meta["streams"] if x["codec_type"] == "video")
        audio = next(x for x in meta["streams"] if x["codec_type"] == "audio")
        if (video["codec_name"], video["width"], video["height"], video["r_frame_rate"], int(video["nb_frames"])) != ("h264", 720, 1280, "25/1", count):
            errors.append(f"{name}实际视频参数不符")
        if audio["codec_name"] != "aac" or audio["channels"] != 2 or abs(float(meta["format"]["duration"]) - count/25) > .05:
            errors.append(f"{name}实际音轨或容器时长不符")
        decoded = subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(file), "-f", "null", "-"],capture_output=True)
        if decoded.returncode or decoded.stderr:
            errors.append(f"{name}完整解码有错：{decoded.stderr.decode()}")
        pcm = np.frombuffer(run("ffmpeg", "-v", "error", "-i", str(file), "-map", "0:a", "-f", "f32le", "-ac", "1", "-ar", "48000", "-"), dtype="<f4")
        rms = float(np.sqrt(np.mean(pcm**2)))
        peak = float(np.max(np.abs(pcm)))
        per_second = [float(np.sqrt(np.mean(pcm[i*48000:(i+1)*48000]**2))) for i in range(count//25)]
        if not .005 < rms < .3 or peak >= .99 or min(per_second) <= .001:
            errors.append(f"{name}存在静音、过载或信号异常")
        media.append({"file": name, "frames":count, "duration":meta["format"]["duration"], "bytes":file.stat().st_size, "sha256":hashlib.sha256(file.read_bytes()).hexdigest(), "audio_rms":rms, "audio_peak":peak, "minimum_one_second_rms":min(per_second), "full_decode_passed":decoded.returncode==0 and not decoded.stderr})
    for name in ("修改前_17秒.png", "修改后_17秒.png"):
        with Image.open(CASE / "参考成果" / name) as image:
            image.load()
            if image.size != (720,1280): errors.append(f"{name}尺寸错误")
    state = json.loads((ROOT / "docs/verification/ai-collaboration-basics/Issue08_验证状态.json").read_text())
    report = {"checked_on": _series_datetime.datetime.now(_SeriesZoneInfo("Asia/Shanghai")).date().isoformat(),"date":"2026-12-08", "errors":errors, "media":media, "editable_scenes":len(entries), "independent_music_track":True, "caption_count":len(dialogues), "spoken_narration":"none by design", "human_listening":state["human_listening"], "issue_acceptance_complete":not errors and state["human_listening"]["status"] == "passed"}
    (REPORT_DIR / 'Issue08_视频与工程检查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    return report


if __name__ == "__main__":
    report = check()
    print(json.dumps(report,ensure_ascii=False,indent=2))
    raise SystemExit(bool(report["errors"]))
