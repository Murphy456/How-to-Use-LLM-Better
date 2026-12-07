"""教师维护工具；学员直接打开工程，不需要执行脚本。"""
from pathlib import Path
import copy
import json
import os
import subprocess
import uuid
import wave
import xml.etree.ElementTree as ET

import numpy as np

BASE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("V01_OUTPUT_DIR", BASE / "参考成果"))
OUT.mkdir(parents=True, exist_ok=True)
ASSETS = BASE / "素材"


def prop(node, name, value):
    item = node.find(f"property[@name='{name}']")
    if item is None:
        item = ET.SubElement(node, "property", {"name": name})
    item.text = str(value)


def captions():
    lines = ["南风烘焙，冬日上新", "肉桂卷与原味司康", "12月5日至12月13日", "每日13:00后出炉", "门店自提", "详情请到店咨询"]
    header = """[Script Info]
; Teaching simulation; no spoken narration
LayoutResX: 720
LayoutResY: 1280
PlayResX: 720
PlayResY: 1280
ScaledBorderAndShadow: yes
ScriptType: v4.00+
WrapStyle: 0
YCbCr Matrix: TV.709

[Kdenlive Extradata]
MaxLayer: 0
DefaultStyles: Default

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans CJK SC,42,&H003E3025,&H000000FF,&H00F2F7FB,&H00F2F7FB,-1,0,0,0,100,100,0,0,1,1,0,2,45,45,184,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = [f"Dialogue: 0,0:00:{i*5:02}.00,0:00:{(i+1)*5:02}.00,Default,,0,0,0,,{text}" for i, text in enumerate(lines)]
    (BASE / "bakery.kdenlive.ass").write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    (OUT / "字幕.srt").write_text("\n\n".join(f"{i+1}\n00:00:{i*5:02},000 --> 00:00:{(i+1)*5:02},000\n{text}" for i, text in enumerate(lines)) + "\n", encoding="utf-8")
    (OUT / "修改前_字幕.srt").write_text((OUT / "字幕.srt").read_text().replace("13:00", "15:00"), encoding="utf-8")


def make_panels():
    titles = ["冬日上新", "两款面包", "这一期", "刚出炉", "带回家", "来店看看"]
    for i, title in enumerate(titles, 1):
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="720" height="1280" viewBox="0 0 720 1280">
<rect width="720" height="1280" fill="#FBF7F2"/>
<g font-family="Noto Sans CJK SC" fill="#25303E">
<text x="50" y="83" font-size="26" letter-spacing="6">南风烘焙</text>
<text x="50" y="190" font-size="64" font-weight="700">{title}</text>
<text x="50" y="235" font-size="20" fill="#785F48">一份日常的暖意</text>
<rect x="50" y="275" width="620" height="620" fill="#E5D5C6"/>
<image x="50" y="275" width="620" height="620" xlink:href="面包示意.jpg"/>
<path d="M50 950 H670" stroke="#B59575" stroke-width="2"/>
<text x="50" y="990" font-size="18" fill="#785F48">{i:02} / 06</text>
<text x="360" y="1208" text-anchor="middle" font-size="18" fill="#785F48">教学模拟 · AI示意图</text>
</g></svg>'''
        src = ASSETS / f"画面{i:02}.svg"
        src.write_text(svg, encoding="utf-8")
        subprocess.run(["inkscape", str(src), "--export-type=png", f"--export-filename={OUT / 'panel-temp.png'}"], check=True, capture_output=True)
        # FFmpeg only changes the export encoding; all composition lives in SVG.
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(OUT / "panel-temp.png"), "-q:v", "2", str(ASSETS / f"画面{i:02}.jpg")], check=True)
    (OUT / "panel-temp.png").unlink()


def make_music():
    rate, duration = 48000, 30
    sample = np.arange(rate * duration) / rate
    audio = np.zeros_like(sample)
    # Original C-Am-F-G arpeggio, 80 bpm; no third-party recording.
    chords = [[261.6256, 329.6276, 391.9954], [220, 261.6256, 329.6276], [174.6141, 220, 261.6256], [195.9977, 246.9417, 293.6648]]
    for beat in range(40):
        begin = beat * .75
        age = sample - begin
        envelope = np.where((age >= 0) & (age < 1.8), (1 - np.exp(-np.maximum(age, 0) * 70)) * np.exp(-np.maximum(age, 0) * 3), 0)
        frequency = chords[(beat // 4) % 4][beat % 3]
        audio += envelope * (np.sin(2 * np.pi * frequency * age) + .24 * np.sin(4 * np.pi * frequency * age))
    fade = np.minimum(1, sample / .4) * np.minimum(1, (duration - sample) / .8)
    audio = audio / np.max(np.abs(audio)) * .22 * fade
    stereo = np.column_stack([audio, audio * .94])
    temporary = OUT / "music-temp.wav"
    with wave.open(str(temporary), "wb") as sound:
        sound.setnchannels(2)
        sound.setsampwidth(2)
        sound.setframerate(rate)
        sound.writeframes((stereo * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(temporary), "-c:a", "libvorbis", "-q:a", "5", str(ASSETS / "轻音乐.ogg")], check=True)
    temporary.unlink()


def make_project():
    root = ET.parse(BASE / "工程模板.mlt").getroot()
    root.set("root", "")
    profile = root.find("profile")
    profile.attrib.update(description="Vertical 720x1280 25 fps", width="720", height="1280", display_aspect_num="9", display_aspect_den="16")
    old = root.find("producer[@id='producer1']")
    root.remove(old)
    main_bin = root.find("playlist[@id='main_bin']")
    for entry in list(main_bin.findall("entry")):
        if entry.get("producer") == "producer1":
            main_bin.remove(entry)
    video = root.find("playlist[@id='playlist4']")
    for child in list(video):
        video.remove(child)
    for i in range(1, 7):
        image = copy.deepcopy(old)
        image.set("id", f"image{i}")
        for name, value in {"resource":f"素材/画面{i:02}.jpg", "meta.media.width":720, "meta.media.height":1280, "kdenlive:id":i+3, "kdenlive:clipname":f"画面{i:02}", "kdenlive:control_uuid":"{"+str(uuid.uuid4())+"}"}.items():
            prop(image, name, value)
        for name in ("kdenlive:file_hash", "kdenlive:file_size"):
            node = image.find(f"property[@name='{name}']")
            if node is not None:
                image.remove(node)
        root.insert(list(root).index(video), image)
        entry = ET.SubElement(video, "entry", producer=f"image{i}", **{"in":"0", "out":"124"})
        prop(entry, "kdenlive:id", i+3)
        ET.SubElement(main_bin, "entry", producer=f"image{i}", **{"in":"0", "out":"124"})
    sound = ET.Element("chain", id="music", **{"in":"0", "out":"749"})
    for name, value in {"resource":"素材/轻音乐.ogg", "mlt_service":"avformat", "length":750, "eof":"pause", "set.test_image":1, "video_index":-1, "audio_index":0, "kdenlive:id":10, "kdenlive:clipname":"轻音乐", "kdenlive:clip_type":1, "kdenlive:duration":"00:00:30:00", "kdenlive:control_uuid":"{"+str(uuid.uuid4())+"}"}.items():
        prop(sound,name,value)
    root.insert(list(root).index(root.find("playlist[@id='playlist2']")), sound)
    ET.SubElement(root.find("playlist[@id='playlist2']"), "entry", producer="music", **{"in":"0", "out":"749"})
    ET.SubElement(main_bin, "entry", producer="music", **{"in":"0", "out":"749"})
    sequence = next(t for t in root.findall("tractor") if t.get("id", "").startswith("{"))
    for name, value in {"kdenlive:clipname":"南风烘焙30秒", "kdenlive:duration":"00:00:30.000", "kdenlive:maxduration":750, "kdenlive:sequenceproperties.position":0, "kdenlive:sequenceproperties.zoneout":750, "kdenlive:sequenceproperties.subtitlesList":json.dumps([{"file":"bakery.kdenlive.ass","id":0,"name":"说明字幕"}],ensure_ascii=False)}.items():
        prop(sequence,name,value)
    subtitle_filter = next(f for f in sequence.findall("filter") if f.findtext("property[@name='mlt_service']") == "avfilter.subtitles")
    prop(subtitle_filter, "av.filename", "bakery.kdenlive.ass")
    for node in (sequence, root.find("tractor[@id='tractor1']"), root.find("tractor[@id='tractor2']"),root.find("tractor[@id='tractor4']")):
        node.set("out", "749")
    root.find("tractor[@id='tractor4']/track").set("out","749")
    prop(main_bin,"kdenlive:docproperties.profile","")
    prop(main_bin,"kdenlive:docproperties.browserurl", ".")
    ET.indent(root)
    ET.ElementTree(root).write(BASE / "bakery.kdenlive", encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    captions()
    make_panels()
    make_music()
    make_project()
    print(json.dumps({"project":str(BASE / "bakery.kdenlive"),"seconds":30,"scenes":6},ensure_ascii=False))
