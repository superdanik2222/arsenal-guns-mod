import os, json, zlib, struct

def make_png(path, pixels):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    h, w = len(pixels), len(pixels[0])
    raw = b"".join(b"\x00" + b"".join(bytes(p) for p in row) for row in pixels)
    def chunk(tag, data):
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack("!IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

T = (0, 0, 0, 0)
D = (32, 35, 40, 255)
G = (65, 85, 50, 255)
Y = (230, 195, 50, 255)
ammo_grid = [
    [T]*16, [T]*16,
    [T,T,T,T]+[D]*8+[T,T,T,T],
    [T,T,T,D]+[G]*8+[D,T,T,T],
    [T,T,T,D]+[G]*8+[D,T,T,T],
    [T,T,T,D]+[Y]*8+[D,T,T,T],
    [T,T,T,D]+[Y]*8+[D,T,T,T],
    [T,T,T,D]+[G]*8+[D,T,T,T],
    [T,T,T,D]+[G]*8+[D,T,T,T],
    [T,T,T,D]+[G]*8+[D,T,T,T],
    [T,T,T,D]+[G]*8+[D,T,T,T],
    [T,T,T,D]+[G]*8+[D,T,T,T],
    [T,T,T,T]+[D]*8+[T,T,T,T],
    [T]*16, [T]*16, [T]*16
]
make_png("src/main/resources/assets/arsenalguns/textures/item/ammo_545.png", ammo_grid)

tex_3d = [[(55, 60, 68, 255) for _ in range(16)] for _ in range(16)]
for y in range(4, 8):
    for x in range(16): tex_3d[y][x] = (138, 82, 38, 255)
for y in range(8, 12):
    for x in range(16): tex_3d[y][x] = (210, 95, 25, 255)
for y in range(12, 16):
    for x in range(16): tex_3d[y][x] = (32, 35, 40, 255)
make_png("src/main/resources/assets/arsenalguns/textures/item/aks74u.png", tex_3d)

def box_faces(uv):
    return {
        "north": {"uv": uv, "texture": "#0"},
        "east": {"uv": uv, "texture": "#0"},
        "south": {"uv": uv, "texture": "#0"},
        "west": {"uv": uv, "texture": "#0"},
        "up": {"uv": uv, "texture": "#0"},
        "down": {"uv": uv, "texture": "#0"}
    }

Z3 = list((0, 0, 0))

aks_3d_json = {
    "textures": {"0": "arsenalguns:item/aks74u", "particle": "arsenalguns:item/aks74u"},
    "elements": [
        {"from": [7.0, 7.0, 5.0], "to": [9.0, 9.5, 13.0], "faces": box_faces([0, 0, 4, 4])},
        {"from": [7.1, 7.2, 1.5], "to": [8.9, 9.2, 5.0], "faces": box_faces([0, 4, 4, 8])},
        {"from": [7.5, 8.0, -1.5], "to": [8.5, 9.0, 1.5], "faces": box_faces([0, 12, 4, 16])},
        {"from": [7.2, 4.0, 10.5], "to": [8.8, 7.0, 12.2], "rotation": {"angle": 22.5, "axis": "x", "origin": [8, 7, 11]}, "faces": box_faces([0, 12, 4, 16])},
        {"from": [7.2, 2.5, 6.2], "to": [8.8, 7.2, 8.5], "rotation": {"angle": -22.5, "axis": "x", "origin": [8, 7, 7]}, "faces": box_faces([0, 8, 4, 12])},
        {"from": [7.5, 6.5, 13.0], "to": [8.5, 9.2, 18.0], "faces": box_faces([0, 0, 4, 4])}
    ],
    "display": {
        "thirdperson_righthand": {"rotation": Z3, "translation": [0, 1.5, -2.0], "scale": [0.75, 0.75, 0.75]},
        "firstperson_righthand": {"rotation": [0, -5, 0], "translation": [-1.5, 3.0, -2.5], "scale": [0.85, 0.85, 0.85]},
        "gui": {"rotation": [25, -45, 0], "translation": [1.0, 0.5, 0], "scale": [0.75, 0.75, 0.75]},
        "ground": {"rotation": Z3, "translation": Z3, "scale": [0.5, 0.5, 0.5]}
    }
}

files = {
    "src/main/resources/fabric.mod.json": '''{
  "schemaVersion": 1,
  "id": "arsenalguns",
  "version": "0.1-beta",
  "name": "Arsenal Guns Mod",
  "description": "Arsenal Guns Mod 0.1 beta",
  "environment": "*",
  "entrypoints": {
    "main": ["com.arsenal.guns.ArsenalGunsMod"],
    "client": ["com.arsenal.guns.ArsenalGunsClient"]
  },
  "depends": {
    "fabricloader": ">=0.16.0",
    "minecraft": "1.21.11",
    "java": ">=21",
    "fabric-api": "*"
  }
}''',
    "src/main/resources/assets/arsenalguns/items/aks74u.json": '{"model":{"type":"minecraft:model","model":"arsenalguns:item/aks74u"}}',
    "src/main/resources/assets/arsenalguns/items/ammo_545.json": '{"model":{"type":"minecraft:model","model":"arsenalguns:item/ammo_545"}}',
    "src/main/resources/assets/arsenalguns/models/item/aks74u.json": json.dumps(aks_3d_json, indent=2),
    "src/main/resources/assets/arsenalguns/models/item/ammo_545.json": '{"parent":"minecraft:item/generated","textures":{"layer0":"arsenalguns:item/ammo_545"}}',
    "src/main/resources/assets/arsenalguns/lang/ru_ru.json": '''{
  "item.arsenalguns.aks74u": "АКС-74У",
  "item.arsenalguns.ammo_545": "Патроны 5.45x39 мм",
  "itemGroup.arsenalguns.tab": "Arsenal Guns Mod"
}''',
    "src/main/resources/assets/arsenalguns/lang/en_us.json": '''{
  "item.arsenalguns.aks74u": "AKS-74U",
  "item.arsenalguns.ammo_545": "5.45x39mm Ammo",
  "itemGroup.arsenalguns.tab": "Arsenal Guns Mod"
}'''
}

for p, content in files.items():
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)

print("Готово! 3D-модель АКС-74У и файлы мода созданы.")
