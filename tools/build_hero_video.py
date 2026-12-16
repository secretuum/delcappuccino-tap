#!/usr/bin/env python3
"""Hero video of /, /kk/, /en/ (owner 16.12.2026: «видео и картинки стали слишком пережаты»).

The hero is a tall box on phones (about 390×540 CSS px, 1170×1620 device px) and a near-square box on desktop (536×580),
so the source is vertical: the owner's own app clip «латте печенье», v11/latte-pechenye.mp4 in the app media folder
(1440×2560, 48 fps, 8 s, made with AI, XMP mark «создано ИИ»; history — docs/COORDINATION.md, «Медиа мобильного приложения»).
A mug of latte with rosetta art stands still on a cream table; a hand puts two cookies next to it.

What we do: real time at 24 fps (every 2nd frame), light denoise (the AI film grain costs bits and looks like noise
when scaled down), 720×1280, no audio. Seamless loop as in tools/build_sub_video.py: the last XFADE seconds dissolve into
the first ones (the cookies fade out, the mug stays), so the clip starts at XFADE — before the hand comes in (1.0 s).
H.264 (CRF 18, about 1.5 Mbit/s, faststart, XMP mark «создано ИИ» like the app media — tools/xmp_ai.py) and VP9 webm
(CRF 24, first <source>); poster — webp 1080×1920 q80 of the first frame of the loop (no jump when the video starts).

Run from the repository root:
    python3 tools/build_hero_video.py [source, default: the app clip v11/latte-pechenye.mp4] [folder, default assets]
Prints file names with the hash — put them into index.html (hero), then run tools/seo_jsonld.py and tools/sw_version.py.
Needs ffmpeg (libx264, libvpx-vp9, libwebp). Credits — docs/LICENSES-media.md.

    python3 tools/build_hero_video.py --grill-poster
The «Курица гриль» promo poster at the card's phone size at DPR 3 (16:9 video over a 358×240 card → 427×240 CSS px →
1280×720), from frame 30 of assets/grill-closeup.*.mp4 (the frame of the old poster), lanczos + light unsharp, q56 to stay
under the 40 KB poster limit (tests/test_perf.py). The video itself is only 910×512: a sharper card needs a better source
from the owner. Put the printed name into GRILL_VIDEO (tools/seo_jsonld.py).
"""
import os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from build_sub_video import run, hashed  # noqa: E402  same ffmpeg call and hashed names as the old hero clip
import xmp_ai  # noqa: E402

SRC = os.path.join(ROOT, 'media', 'app', 'v11', 'latte-pechenye.mp4')
FPS, XFADE = 24, 0.75                                   # real time; end → start dissolve (s), the hand enters at 1.0 s
DENOISE = 'hqdn3d=1.5:1.5:3:3'
W, H = 720, 1280
POSTER_W, POSTER_H = 1080, 1920
X264 = ['-c:v', 'libx264', '-preset', 'veryslow', '-crf', '18', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart']
VP9 = ['-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '24', '-row-mt', '1', '-deadline', 'good', '-cpu-used', '1', '-pix_fmt', 'yuv420p', '-fflags', '+bitexact']


def duration(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                         check=True, capture_output=True, text=True).stdout
    return float(out)


GRILL_SRC = os.path.join(ROOT, 'assets', 'grill-closeup.701739c2.mp4')
GRILL_FRAME, GRILL_W, GRILL_H, GRILL_Q = 30, 1280, 720, 56


def grill_poster(out):
    with tempfile.TemporaryDirectory() as d:
        webp = os.path.join(d, 'g.webp')
        run(['-i', GRILL_SRC, '-vf', "select='eq(n\\,%d)',scale=%d:%d:flags=lanczos,unsharp=5:5:0.4:5:5:0" % (GRILL_FRAME, GRILL_W, GRILL_H),
             '-frames:v', '1', '-c:v', 'libwebp', '-quality', str(GRILL_Q), '-compression_level', '6', webp])
        hashed(webp, 'grill-poster', 'webp', out)


def main():
    if sys.argv[1:2] == ['--grill-poster']:
        return grill_poster(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'assets'))
    src = os.path.expanduser(sys.argv[1]) if len(sys.argv) > 1 else SRC
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'assets')
    length = duration(src)
    base = '[0:v]fps=%d,%s,scale=%d:%d:flags=lanczos,setsar=1,split[a][b];' % (FPS, DENOISE, W, H)
    # [a] from XFADE to the end, [b] the first XFADE: the end of [a] dissolves into the start of [b] → the loop closes on frame XFADE
    graph = (base + '[a]trim=%s,setpts=PTS-STARTPTS[body];[b]trim=0:%s,setpts=PTS-STARTPTS[head];'
             '[body][head]xfade=transition=fade:duration=%s:offset=%s,format=yuv420p[v]'
             % (XFADE, XFADE, XFADE, round(length - 2 * XFADE, 4)))
    with tempfile.TemporaryDirectory() as d:
        raw, mp4, webm, webp = (os.path.join(d, n) for n in ('raw.mp4', 'v.mp4', 'v.webm', 'p.webp'))
        run(['-i', src, '-filter_complex', graph, '-map', '[v]', '-an'] + X264 + [raw])
        with open(raw, 'rb') as f:
            data = xmp_ai.stamp(f.read())
        with open(mp4, 'wb') as f:
            f.write(data)
        run(['-i', src, '-filter_complex', graph, '-map', '[v]', '-an'] + VP9 + [webm])
        run(['-i', src, '-vf', 'fps=%d,trim=start_frame=%d,%s,scale=%d:%d:flags=lanczos' % (FPS, round(XFADE * FPS), DENOISE, POSTER_W, POSTER_H),
             '-frames:v', '1', '-c:v', 'libwebp', '-quality', '80', '-compression_level', '6', webp])
        for path, name, ext in ((mp4, 'latte-hero', 'mp4'), (webm, 'latte-hero', 'webm'), (webp, 'latte-hero-poster', 'webp')):
            hashed(path, name, ext, out)


if __name__ == '__main__':
    main()
