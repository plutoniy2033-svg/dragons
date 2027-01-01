"""data and resource pack of the grown dragons.  python build_evo.py <world dir> <pack.zip>   INTERNAL (names and numbers of the variants: also used by the adventure)"""
import sys, os, json, zipfile; from drg import JAR, H
R = lambda p: json.loads(zipfile.ZipFile(JAR).read("data/uselessreptile/uselessreptile/" + p))
KIND = {"ember": dict(ru="Пламенный великан", scale=2.0, hp=160., speed=.95, vert=.5, turn=3.2, dmg=16., pitch=.5), "violet": dict(ru="Лиловая тень", scale=1.45, hp=120., speed=1.05, vert=.55, turn=5., dmg=12., pitch=1.12)}
def main(W, ZP):
    D = os.path.join(W, "datapacks", "evo_dragons"); Z = zipfile.ZipFile(ZP, "w", zipfile.ZIP_DEFLATED); lang = {}
    def jw(p, o): p = os.path.join(D, p); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    jw("pack.mcmeta", {"pack": {"description": "Выросшие драконы", "min_format": [101, 0], "max_format": [101, 1]}}); Z.writestr("pack.mcmeta", json.dumps({"pack": {"description": "Выросшие драконы", "min_format": [80, 0], "max_format": [200, 0]}}, ensure_ascii=False))
    for n, k in KIND.items():
        for ext, sub in (("geo", "models"), ("animation", "animations")): jw(f"data/evo/biscuit_roll/{sub}/entity/{n}.{ext}.json", json.load(open(f"{H}/_out/{n}.{ext}.json")))
        Z.write(f"{H}/_out/{n}.png", f"assets/evo/textures/entity/{n}.png"); m = R("dragon_model/wyvern/brown.json"); m["model_data"] = {"animation": f"evo:biscuit_roll/animations/entity/{n}.animation.json", "model": f"evo:biscuit_roll/models/entity/{n}.geo.json", "texture": f"evo:textures/entity/{n}.png"}; [s.update(pitch=round(s.get("pitch", 1.) * k["pitch"], 2)) for s in m["sounds"]]; jw(f"data/evo/uselessreptile/dragon_model/{n}.json", m)
        a = R("base_attribute_values/wyvern/default.json"); a.update({"minecraft:scale": k["scale"], "minecraft:max_health": k["hp"], "minecraft:flying_speed": k["speed"], "minecraft:attack_damage": k["dmg"], "uselessreptile:dragon.vertical_speed": k["vert"], "uselessreptile:dragon.flying_rotation_speed": k["turn"]}); jw(f"data/evo/uselessreptile/base_attribute_values/{n}.json", a)
        jw(f"data/evo/uselessreptile/variant/{n}.json", {"type": "uselessreptile:wyvern", "abilities": "uselessreptile:wyvern/default", "base_attribute_values": f"evo:{n}", "dragon_model": f"evo:{n}", "equipment": "evo:grown", "interaction_settings": "uselessreptile:wyvern/default", "name": f"evo_{n}", "spawn_conditions": "uselessreptile:cannot_spawn", "targeting_settings": "uselessreptile:wyvern/default", "variant_name_key": f"variant.evo.{n}"}); lang[f"variant.evo.{n}"] = k["ru"]
    # the armour was cut for the young ones: it still protects, but is not drawn on the grown body
    jw("data/evo/biscuit_roll/models/entity/none.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.none", "texture_width": 16, "texture_height": 16}, "bones": [{"name": "front", "pivot": [0, 0, 0]}]}]}); eq = R("equipment/wyvern/default.json"); e_ = eq.get("equipment", eq)
    for i, d in e_.items():
        if "saddle" in i:          # only the seat: the bridle was cut for the old neck and head
            m_ = d["model_data"]["model"]; g = json.loads(zipfile.ZipFile(JAR).read("data/uselessreptile/" + m_.split(":")[1])); [q.pop("cubes", None) for q in g["minecraft:geometry"][0]["bones"] if q["name"].startswith(("neck", "head", "jaw", "rope"))]; [q.pop("poly_mesh", None) for q in g["minecraft:geometry"][0]["bones"]]; s_ = i.split(":")[1]; jw(f"data/evo/biscuit_roll/models/entity/{s_}.geo.json", g); d["model_data"]["model"] = f"evo:biscuit_roll/models/entity/{s_}.geo.json"
        else: d["model_data"]["model"] = "evo:biscuit_roll/models/entity/none.geo.json"
    jw("data/evo/uselessreptile/equipment/grown.json", eq)
    for l in ("ru_ru", "en_us"): Z.writestr(f"assets/evo/lang/{l}.json", json.dumps(lang, ensure_ascii=False))
    Z.close(); print("pack MB", round(os.path.getsize(ZP) / 1e6, 1))
if __name__ == "__main__": main(*sys.argv[1:3])
