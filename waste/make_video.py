"""Make the narrated story video for the waste-workers post: waste/out/whose-hands.mp4 (1920x1080).

Each slide is an AI-generated illustration from waste/images (labelled as such on screen) or a text
card, with a slow zoom, the narration as a subtitle, and an Indian-English synthesized voice (edge-tts).
No music. Run with a Python that has playwright, edge_tts, imageio_ffmpeg and mutagen:
    python waste/make_video.py
"""
import asyncio
import base64
import subprocess
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from mutagen.mp3 import MP3
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
WORK = OUT / "work4"
WORK.mkdir(parents=True, exist_ok=True)
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
VOICE, RATE = "en-IN-PrabhatNeural", "+10%"
PAD, FPS = 0.6, 30

# (image name or ("card", title, [lines]), narration)
SLIDES = [
    ("w01-cover", "A broken mirror. A plate of fish bones. An elderly woman with wounded hands. And one uncomfortable question that changed how I look at technology, and at the people who clean up after us."),
    ("w02-lunch", "Last weekend, my brother-in-law and I enjoyed a delicious fish curry and fish fry. Good food, family conversations, a movie. After the meal, we scraped the fish bones into the dustbin. Just like we always do."),
    (("card", "The next morning", ["My brother-in-law was trimming his beard…", "…and the mirror slipped and broke."]),
     "The next morning, my brother-in-law was trimming his beard, when the mirror slipped and broke."),
    ("w04-careless", "I collected the broken pieces, put them in a carry bag, and threw it into the same dustbin. Then banana peels. Leftover food. Things we didn't want to touch. I didn't think twice."),
    ("w06-van", "Every morning, around seven, a garbage vehicle arrives. Someone takes our waste away. Our house becomes clean, and our responsibility feels complete. At least, that's what I believed."),
    ("w05-office2", "A few days later, at the office, a thought hit me. What happened to that broken mirror? Who opens that bag? What if someone puts their hand inside, without knowing there is broken glass?"),
    (("card", "The uncomfortable truth", ["I protected my own hands from the broken glass…", "…by putting someone else's hands at risk."]),
     "And I realized something uncomfortable. I had protected my own hands from the broken glass, by putting someone else's hands at risk."),
    ("w07-woman", "In our area, an elderly woman separates the collected waste by hand. I went to meet her, and she let me visit her home. There were wounds on her body. Rashes, allergies, infections. And still, she does this work, every single day."),
    ("w08-hands", "I kept thinking. What if my broken mirror had cut her fingers? What if the fish bones had pierced her skin?"),
    ("w09-twohands", "My hands earn a living through technology. Her hands earn a living by handling our waste. Both of us work hard. But the risks we face are completely different."),
    ("w10-danger", "Diapers. Broken bottles. Razor blades. Expired medicines. Fish bones. All mixed together. We save two minutes. Someone else faces the risk. The problem doesn't disappear when the garbage leaves our house. It becomes someone else's problem."),
    (("card", "I'm an AI engineer", ["We build agents, assistants, powerful models…", "So why are people still risking their health", "to separate our garbage?"]),
     "I work in artificial intelligence. We build agents, assistants, and ever more powerful models. But if AI is becoming so intelligent, why are people still risking their health, just to separate our garbage?"),
    ("w11-glove", "My first idea was smart gloves, that warn before you touch something sharp. But they would be expensive, and the people who need them most might not afford them. A solution must be affordable, practical, and accessible."),
    ("w12-whichbin", "Idea one. A Which Bin assistant, on WhatsApp. Take a photo, or ask in Telugu, Hindi or Tamil, and it tells you how to dispose of it safely, following your city's rules."),
    ("w13-warning", "Idea two. A simple warning label. Danger, sharp objects inside. A small warning at the right moment could prevent an injury."),
    ("w14-dataset", "Idea three. An open dataset of Indian household waste. Coconut shells, temple flowers, chips packets, milk packets. Built with consent, so anyone can build tools for social impact."),
    ("w16-community",
     "And more. Gentle feedback for apartment communities. And a voice assistant that helps sanitation workers find healthcare, in their own language."),
    (("card", "Start tonight. No AI needed.", ["Separate wet and dry waste", "Wrap and label sharp objects", "Wrap diapers separately", "Offer water. Show respect."]),
     "But we don't need to wait for AI. Separate wet and dry waste. Wrap and label sharp objects. Wrap diapers separately. Offer water. And treat sanitation workers with dignity and respect."),
    ("w15-hope", "If someone you loved had to open that bag with their hands, would you still throw it away like this? The garbage may leave our homes. But our responsibility shouldn't leave with it."),
    (("card", "Let's build this together", ["Full story and ideas: link in the description", "Working on this? Want to help? Comment below."]),
     "I don't have all the answers. But I have the willingness to start. If you're working on this, or want to help, the full story is linked in the description."),
]

BG_CSS = """*{margin:0;padding:0;box-sizing:border-box}body{width:1920px;height:1080px;overflow:hidden;background:#0f172a}
.blur{position:absolute;inset:-60px;background-size:cover;background-position:center;filter:blur(36px) brightness(.45)}.pic{position:absolute;left:50%;top:40px;height:820px;transform:translateX(-50%);border-radius:14px;box-shadow:0 14px 50px #000a}
.cardwrap{width:1920px;height:1080px;display:flex;align-items:center;justify-content:center;padding-bottom:200px;
          background:radial-gradient(circle at 30% 20%,#1e293b,#0b1120)}
.card{width:1500px;padding:60px 90px;border-left:12px solid #f59e0b;font-family:'Segoe UI',sans-serif}
.card h1{font-size:76px;font-weight:900;color:#fbbf24;margin-bottom:34px}
.card li{font-size:48px;font-weight:600;color:#f8fafc;margin:16px 0 16px 50px}"""
SUB_CSS = """*{margin:0;padding:0;box-sizing:border-box}html,body{background:transparent}body{width:1920px;height:1080px;overflow:hidden;font-family:'Segoe UI',sans-serif}
.band{position:absolute;left:0;right:0;bottom:0;height:230px;background:linear-gradient(transparent,#000c 35%)}
.sub{position:absolute;left:140px;right:140px;bottom:36px;height:160px;display:flex;align-items:center;justify-content:center;
     text-align:center;color:#fff;font-size:40px;font-weight:600;line-height:1.3;text-shadow:0 2px 6px #000}
.tag{position:absolute;left:30px;top:24px;color:#fff;font-size:22px;background:#0008;padding:6px 14px;border-radius:6px}
.title{position:absolute;right:30px;top:24px;color:#fde68a;font-size:22px;background:#0008;padding:6px 14px;border-radius:6px}"""


def uri(name):
    return "data:image/jpeg;base64," + base64.b64encode((HERE / "images" / f"{name}.jpg").read_bytes()).decode()


def page(css, body):
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>'


async def tts_all():
    for i, (_, text) in enumerate(SLIDES):
        p = WORK / f"a{i:02d}.mp3"
        if not p.exists():
            await edge_tts.Communicate(text, VOICE, rate=RATE).save(str(p))


def main():
    asyncio.run(tts_all())
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        for i, (vis, text) in enumerate(SLIDES):
            if isinstance(vis, tuple):
                bg = f'<div class="cardwrap"><div class="card"><h1>{vis[1]}</h1><ul>{"".join(f"<li>{l}</li>" for l in vis[2])}</ul></div></div>'
                tag = ""
            else:
                bg = f'<div class="blur" style="background-image:url({uri(vis)})"></div><img class="pic" src="{uri(vis)}">'
                tag = '<div class="tag">AI-generated illustration · inspired by a real experience · not the actual people</div>'
            pg.set_content(page(BG_CSS, bg)); pg.wait_for_timeout(200)
            pg.screenshot(path=str(WORK / f"b{i:02d}.png"))
            pg.set_content(page(SUB_CSS, f'<div class="band"></div><div class="sub">{text}</div>{tag}'
                                         f'<div class="title">Whose hands touch it next?</div>'))
            pg.wait_for_timeout(100)
            pg.screenshot(path=str(WORK / f"t{i:02d}.png"), omit_background=True)
        b.close()

    parts = []
    for i in range(len(SLIDES)):
        dur = MP3(str(WORK / f"a{i:02d}.mp3")).info.length + PAD
        n = int(dur * FPS)
        part = WORK / f"p{i:02d}.mp4"
        zoom = f"zoompan=z='1+0.07*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
        fc = (f"[0:v]scale=3840:2160,{zoom}[z];[z][1:v]overlay=0:0:shortest=1,"
              f"fade=t=in:st=0:d=0.4,fade=t=out:st={dur-0.4:.2f}:d=0.4,format=yuv420p[v]")
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(WORK / f"b{i:02d}.png"),
                        "-loop", "1", "-framerate", str(FPS), "-i", str(WORK / f"t{i:02d}.png"),
                        "-i", str(WORK / f"a{i:02d}.mp3"), "-filter_complex", fc, "-map", "[v]", "-map", "2:a",
                        "-af", f"apad=pad_dur={PAD}", "-t", f"{dur:.2f}", "-c:v", "libx264", "-preset", "medium",
                        "-crf", "20", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", str(part)],
                       check=True)
        parts.append(part)
        print("slide", i, f"{dur:.1f}s", flush=True)
    lst = WORK / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts))
    final = OUT / "whose-hands.mp4"
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    "-movflags", "+faststart", str(final)], check=True)
    print("wrote", final)


if __name__ == "__main__":
    main()
