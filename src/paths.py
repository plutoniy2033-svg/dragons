"""where things live on this computer; settings.json in the root folder (see README) overrides the search"""
import glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BUILD = os.path.join(ROOT, "build")
def _find(key, patterns, hint):
    f = os.path.join(ROOT, "settings.json"); own = json.load(open(f, encoding="utf-8")).get(key) if os.path.exists(f) else None
    if own and not os.path.exists(own): raise SystemExit(f"settings.json: {key}: нет такого файла: {own}")
    hits = [own] if own else sorted(h for p in patterns for h in glob.glob(os.path.expandvars(p)))
    if not hits: raise SystemExit(hint)
    return hits[-1]
mod = lambda: _find("mod", [r"%APPDATA%\.minecraft\mods\useless-reptile-*.jar"], 'Не нашёл мод Useless Reptile. Укажи путь к его .jar в settings.json: {"mod": "C:/.../useless-reptile-....jar"}')
blender = lambda: _find("blender", [r"C:\Program Files\Blender Foundation\Blender *\blender.exe"], 'Не нашёл Blender. Поставь его (README, шаг 1) или укажи путь в settings.json: {"blender": "C:/.../blender.exe"}')
