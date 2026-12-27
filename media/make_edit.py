"""Builds a short comparison video from the recorded previews and their real timestamps. Nothing is invented:
each panel shows the newest preview that existed at that moment of the run. Needs ffmpeg on PATH. usage: make_edit.py [still]"""
import json, pathlib, subprocess, sys, matplotlib
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parent.parent; F = pathlib.Path(matplotlib.get_data_path()) / "fonts/ttf"
f = lambda s, b=False: ImageFont.truetype(str(F / ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf")), s)
W, H, FPS, PLAY, HOLD = 1920, 1080, 10, 7, 2.5; E = (("blender", "Blender"), ("sculta", "Sculta"), ("bob", "Bob")); BG, FG, DIM = (24, 26, 30), (238, 238, 238), (165, 170, 178)
TASKS = (("T4_retro_radio", "Retro radio"), ("T5_compact_car", "Compact car"), ("T6_stone_arcade", "Stone arcade"))
def card(lines):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im); y = 330
    for t, s, b in lines: d.text((160, y), t, font=f(s, b), fill=FG if b else DIM); y += int(s * 1.9)
    return im
def load(task):
    out = {}
    for e, _ in E:
        d = R / "runs" / f"{task}__{e}"; r = json.loads((d / "result.json").read_text(encoding="utf-8")); log = [json.loads(l) for l in (d / "tool_log.jsonl").read_text(encoding="utf-8").splitlines()]
        pv = [(x["t"], Image.open(d / "previews" / f"preview{x['n']:02d}.png").convert("RGB").crop((480, 480, 960, 960)).resize((580, 580), Image.LANCZOS)) for x in log if x["cmd"] == "preview" and x["ok"]]
        out[e] = {"r": r, "pv": pv, "final": Image.open(d / "renders" / "original_threequarter.png").convert("RGB").resize((580, 580), Image.LANCZOS)}
    return out
def frame(title, D, t, speed, final):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im); d.text((60, 40), title, font=f(46, True), fill=FG)
    d.text((60, 108), "Final result, same renderer for all" if final else f"Working previews at their real time. Sped up {speed:.0f}x. Agent clock {int(t)//60}:{int(t)%60:02d}", font=f(28), fill=DIM)
    for i, (e, n) in enumerate(E):
        x = 60 + i * 610; q = D[e]; r = q["r"]; done = t >= r["agent_wall_s"]; p = [im_ for a, im_ in q["pv"] if a <= t]
        d.rectangle((x, 180, x + 580, 760), fill=(45, 48, 54))
        if final: im.paste(q["final"], (x, 180))
        elif p: im.paste(p[-1], (x, 180))
        else: d.text((x + 170, 450), "no preview yet", font=f(28), fill=DIM)
        d.text((x, 785), n, font=f(38, True), fill=FG)
        d.text((x, 845), f"{r['tokens']['output']:,} output tokens" if final or done else "working", font=f(28), fill=FG if final or done else DIM)
        if final or done: d.text((x, 888), f"{r['agent_wall_s']:.0f} s agent time", font=f(28), fill=DIM)
    d.text((60, 1000), "Claude Opus 5.6, high effort. One run per engine and task. Different runs can give different numbers.", font=f(24), fill=DIM); return im
def frames():
    for _ in range(int(3 * FPS)): yield card([("Same prompt, three 3D engines", 64, True), ("Blender, Sculta and Bob, each driven by a fresh AI agent session", 34, False)])
    for task, title in TASKS:
        D = load(task); T = max(D[e]["r"]["agent_wall_s"] for e, _ in E); n = int(PLAY * FPS)
        for k in range(n): yield frame(title, D, (k + 1) / n * T, T / PLAY, False)
        x = frame(title, D, T, 1, True)
        for _ in range(int(HOLD * FPS)): yield x
    A = {e: sum(json.loads(p.read_text(encoding="utf-8"))["tokens"]["output"] for p in (R / "runs").glob(f"T*__{e}/result.json")) for e, _ in E}
    x = card([("All seven tasks, output tokens", 56, True)] + [(f"{n}: {A[e]:,}", 40, False) for e, n in E] + [("One run each. See PROTOCOL.md and LIMITATIONS.md.", 30, False)])
    for _ in range(int(4 * FPS)): yield x
if __name__ == "__main__":
    if len(sys.argv) > 1: D = load("T5_compact_car"); a = frame("Compact car", D, 180, 40, False); b = frame("Compact car", D, 282, 1, True); s = Image.new("RGB", (W, H)); s.paste(a.resize((W, H // 1)).resize((960, 540)), (0, 0)); s.paste(b.resize((960, 540)), (960, 0)); s.crop((0, 0, W, 540)).save(sys.argv[1]); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-r", "30", str(R / "media" / "process_edit.mp4")], stdin=subprocess.PIPE); last = None
    for im in frames(): p.stdin.write(im.tobytes())
    p.stdin.close(); sys.exit(p.wait())
