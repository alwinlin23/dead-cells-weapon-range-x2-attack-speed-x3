#!/usr/bin/env python3
"""Build the Melee Weapon Range ×2 Steam Workshop upload directory."""

import argparse
import json
from pathlib import Path
import re
import struct

from range_data import APP_ID, BUILD_ID, DEFAULT_GAME, GAME_UPDATE, changes, load_sheets, pack_rows, read_castledb


ROOT = Path(__file__).resolve().parent
TITLE = "Melee Weapon Range ×2 | 近战武器攻击范围×2"
REPO_URL = "https://github.com/alwinlin23/dead-cells-weapon-range-x2"
DESCRIPTION = f"""[h2]简体中文[/h2]

差一格就能砍到？现在可以站远一点试试 😜

近战连招的命中范围乘 2。开局铁剑、长矛、匕首和死神镰刀都能试，震地之刃的地面冲击波也能打得更远。用指虎打小怪，或者拿长矛隔着一段空地戳过去，手感都不一样。

订阅后进游戏，在「选项 → 玩法」打开 Mod 界面。开一局普通模式，在列表里勾选 [b]{TITLE}[/b]。

适用于《死亡细胞》Update {GAME_UPDATE}。国王权杖以身体接触命中，工坊版无法调整这段判定。

觉得哪把武器太离谱，或者发现哪一段连招没打远，欢迎在留言区报一下武器名。

[url={REPO_URL}]GitHub 源码、构建和测试[/url]

[h2]English[/h2]

One step too far to land a hit? Try swinging from there anyway 😜

Melee combo hitboxes have twice the reach. Try the starter sword, spears, daggers or Death's Scythe. The Seismic Strike ground wave goes farther too. Give the short-range gear another shot, or see how far you can poke with a spear.

Subscribe, enable the mod interface in Gameplay options, then start a new Normal Mode run and select [b]{TITLE}[/b].

Supports Dead Cells Update {GAME_UPDATE}. The Workshop build cannot extend the King's Scepter's body-contact hit detection.

If a swing feels over the top or still seems short, drop the weapon name in the comments.

[url={REPO_URL}]Source, build and tests on GitHub[/url]"""


def vdf_string(value):
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def published_id(manifest):
    if manifest.exists():
        match = re.search(r'"publishedfileid"\s+"(\d+)"', manifest.read_text(encoding="utf-8"))
        if match is None:
            raise ValueError(f"Read the Workshop item ID from {manifest} before rebuilding.")
        return match[1]
    return "0"


def build(game_dir, output, item_id=None):
    manifest = output / "workshop.vdf"
    item_id = item_id if item_id is not None else published_id(manifest)
    preview = ROOT / "workshop-preview.png"
    if not preview.is_file():
        raise FileNotFoundError(preview)

    overrides = changes(load_sheets(read_castledb(game_dir)))
    if not overrides.get("weapon"):
        raise ValueError("The installed database has no melee hitboxes to patch.")
    pak = pack_rows(overrides)

    content = output / "content"
    content.mkdir(parents=True, exist_ok=True)
    extra = {entry.name for entry in content.iterdir()} - {"res.pak", "settings.json"}
    if extra:
        raise ValueError(f"Remove unrelated files from the upload directory: {', '.join(sorted(extra))}")
    (content / "res.pak").write_bytes(pak)
    settings = {"name": TITLE, "category": "Gameplay", "visibility": "Public"}
    (content / "settings.json").write_text(json.dumps(settings, ensure_ascii=False) + "\n", encoding="utf-8")

    fields = {
        "appid": APP_ID,
        "publishedfileid": item_id,
        "contentfolder": str(content.resolve()),
        "previewfile": str(preview),
        "visibility": "0",
        "title": TITLE,
        "description": DESCRIPTION,
        "changenote": "v1.0.0 — Double data-driven melee reach / 近战数据判定范围翻倍",
    }
    lines = [f"\t{vdf_string(key)}\t{vdf_string(value)}" for key, value in fields.items()]
    manifest.write_text("\n".join(['"workshopitem"', "{", *lines, "}", ""]), encoding="utf-8")
    return manifest, {table: len(rows) for table, rows in overrides.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-dir", type=Path, default=DEFAULT_GAME, help=f"Steam game folder, tested on build {BUILD_ID}")
    parser.add_argument("--output", type=Path, default=ROOT / "dist/workshop")
    parser.add_argument("--published-id", help="Existing Steam Workshop item ID")
    args = parser.parse_args()
    if args.published_id is not None and re.fullmatch(r"[1-9][0-9]*", args.published_id) is None:
        parser.error("--published-id must be a positive Steam Workshop item ID")
    try:
        manifest, counts = build(args.game_dir.expanduser(), args.output.expanduser(), args.published_id)
    except (OSError, ValueError, KeyError, struct.error) as error:
        parser.exit(1, f"Build failed: {error}\n")
    print(f"{manifest}\n{counts}")


if __name__ == "__main__":
    main()
