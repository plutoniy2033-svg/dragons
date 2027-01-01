"""Драконы: одна команда на всё.
  python dragons.py check                 всё ли установлено
  python dragons.py build [violet|ember]  пересобрать форму, раскраску и движения
  python dragons.py view  [violet|ember]  картинка с разных сторон   -> build/view_<дракон>.png
  python dragons.py film  [violet|ember]  видео с движениями         -> build/film_<дракон>.mp4
  python dragons.py pack                  файлы для игры             -> build/pack
Без имени дракона берётся violet. Оба сразу: all."""
import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(ROOT, "src"); sys.path.insert(0, SRC); import paths
B = paths.BUILD; NAMES = ("violet", "ember"); at = lambda *p: os.path.join(B, *p)
def run(cmd, **env):
    """runs a step; a Blender script that fails still ends with code 0, so its words are read too"""
    r = subprocess.run(cmd, cwd=SRC, env={**os.environ, "PYTHONUTF8": "1", **env}, capture_output=True, text=True, encoding="utf-8", errors="replace"); t = r.stdout + r.stderr
    if r.returncode or "Traceback" in t: sys.exit("ОШИБКА на шаге: " + " ".join(map(str, cmd[:6])) + "\n" + t[-3000:])
    return r.stdout
py = lambda script, *a: run([sys.executable, os.path.join(SRC, script), *a])
bl = lambda script, *a, **env: run([paths.blender(), "-b", "-P", os.path.join(SRC, script), "--", *map(str, a)], **env)
def build(n):
    os.makedirs(B, exist_ok=True); g = at("_g"); stamp = at(f"_shape_{n}"); src = max(os.path.getmtime(os.path.join(SRC, f)) for f in ("drg.py", "sculpt.py", "mesh.py"))
    if not os.path.exists(stamp) or os.path.getmtime(stamp) < src:
        print(n, "- форма...", flush=True)
        if os.path.isdir(g): [os.remove(os.path.join(g, f)) for f in os.listdir(g) if f.startswith(n + "_")]
        with ThreadPoolExecutor(4) as p: list(p.map(lambda i: bl("mesh.py", n, i, 4), range(4)))
        open(stamp, "w").close()
    print(n, "- раскраска...", flush=True); py("skin.py", n); print(n, "- движения...", flush=True); py("anim.py", n); print(n, "готов", flush=True)
def sheet(files, cols, out):
    from PIL import Image
    I = [Image.open(f).convert("RGB") for f in files]; w, h = I[0].size; S = Image.new("RGB", (w * cols, h * -(-len(I) // cols))); [S.paste(i, (k % cols * w, k // cols * h)) for k, i in enumerate(I)]; S.save(out)
def view(n):
    d = at("_view"); os.makedirs(d, exist_ok=True); J = [("idle", 0, "q,face,head,side"), ("walk", .4, "side"), ("sit", 0, "q"), ("fly.straight", 0, "q"), ("fly.glide", .3, "top")]
    with ThreadPoolExecutor(3) as p: list(p.map(lambda j: bl("pv.py", n, os.path.join(d, f"{n}_{j[0]}.png"), j[2], j[0], j[1]), J))
    sheet([os.path.join(d, f"{n}_{c}_{v}.png") for c, _, vs in J for v in vs.split(",")], 2, at(f"view_{n}.png")); print("смотри", at(f"view_{n}.png"))
def film(n):
    if not shutil.which("ffmpeg"): sys.exit("Нужен ffmpeg: winget install Gyan.FFmpeg, потом открой новое окно терминала")
    d = at("_film", n); shutil.rmtree(d, ignore_errors=True); os.makedirs(d); J = [("qg", "idle", 3, 0), ("sg", "walk", 3.8, 0), ("qg", "walk", 2.5, 0), ("beh", "fly.straight", 3, 0), ("beh", "fly.glide", 5, 2.6), ("sideair", "fly.straight", 3, 0), ("qg", "sit", 2.5, 0)]
    with ThreadPoolExecutor(3) as p: list(p.map(lambda k: bl("pv.py", n, os.path.join(d, f"{k[0]}.png"), k[1][0], k[1][1], 0, FILM=str(k[1][2]), YAW=str(k[1][3])), enumerate(J)))
    for i, f in enumerate(sorted(f for f in os.listdir(d) if f.endswith(".jpg"))): os.rename(os.path.join(d, f), os.path.join(d, f"all{i:05d}.jpg"))
    run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(d, "all%05d.jpg"), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", at(f"film_{n}.mp4")]); print("смотри", at(f"film_{n}.mp4"))
def pack():
    miss = [n for n in NAMES if not os.path.exists(at("_out", f"{n}.animation.json"))]; [build(n) for n in miss]; out = at("pack"); shutil.rmtree(out, ignore_errors=True); os.makedirs(out); print(py("build_evo.py", out, os.path.join(out, "EvoDragons.zip")).strip()); print("готово:", out)
def check():
    print("Python", sys.version.split()[0]); import numpy, PIL; print("numpy", numpy.__version__, "| Pillow", PIL.__version__); print("мод:", paths.mod()); print("Blender:", paths.blender()); bl("mesh.py", "violet", 9999, 10000); print("Blender умеет всё нужное"); print("ffmpeg:", shutil.which("ffmpeg") or "нет (нужен только для film)"); print("ВСЁ ГОТОВО")
if __name__ == "__main__":
    a = sys.argv[1:] or ["help"]; who = a[1] if len(a) > 1 else "violet"
    if a[0] in ("pack", "check"): globals()[a[0]]()
    elif a[0] in ("build", "view", "film") and who in (*NAMES, "all"): [globals()[a[0]](n) for n in (NAMES if who == "all" else (who,))]
    else: sys.exit(__doc__)
