#!/usr/bin/env python3
"""Build the Melee Weapon Range ×2 Steam Workshop upload directory."""

import argparse
import json
from pathlib import Path
import re
import struct

from range_data import (
    APP_ID, BUILD_ID, DEFAULT_GAME, GAME_UPDATE, TRIPLE_SPEED_ID, changes,
    combine_speed_and_range, installed_speed_pak, load_sheets, pack_rows,
    read_castledb, read_speed_rows,
)


ROOT = Path(__file__).resolve().parent
TITLE = "Melee Weapon Range ×2 | 近战武器攻击范围×2"
RANGE_ITEM_ID = "3849121971"
REPO_URL = "https://github.com/alwinlin23/dead-cells-weapon-range-x2"
ALL_LEGEND_URL = "https://steamcommunity.com/sharedfiles/filedetails/?id=3848574574"
DESCRIPTION = f"""[h2]简体中文[/h2]

又拿回那套老装备了？换个攻击范围试试。

商店刷出指虎，嫌手短，看一眼就走。碰上用惯的那把，又顺手买了。我做这个 Mod 就是想看看，平时懒得捡的武器，打远一点会不会更顺手。

近战连招每一段的命中范围都翻倍了。指虎可以站开一点打，拿长矛就试试隔多远还能戳到怪。下回掉了把平时会回收的武器，先带它过一张图。震地之刃的地面冲击波和蛇牙的索敌距离也会变长。

订阅后进游戏，在「选项 → 玩法」打开 Mod 界面。开一局普通模式，在列表里勾选 [b]{TITLE}[/b]。

做 All Legend 也是这个想法。商店里那把一直没买过的剑，挂了个 L，说不定就想买下来砍两下。[url={ALL_LEGEND_URL}]试试 All Legend · 全武器传奇[/url]

适用于《死亡细胞》Update {GAME_UPDATE}。国王权杖以身体接触命中，工坊版无法调整这段判定。

觉得哪把武器太离谱，或者发现哪一段连招没打远，欢迎在留言区报一下武器名。

三倍攻速也改了同一批武器，两款工坊 Mod 会冲突。想叠加这两个效果，GitHub 里有合并包的做法。

[url={REPO_URL}]GitHub 源码、构建和测试[/url]

[h2]English[/h2]

Back to the same old loadout? Try giving melee twice the reach.

Gauntlets in the shop? Too short. Then I spot the weapon I always use and buy it again. I wanted to see if a bit more reach would get me to pick up something different.

Each hit in a melee combo reaches twice as far. Try the gauntlets from a step back, or see how much of a gap you can poke across with a spear. Next time a weapon you'd usually recycle drops, take it through a biome first. Seismic Strike's ground wave and Snake Fangs' target search reach farther too.

Subscribe, enable the mod interface in Gameplay options, then start a new Normal Mode run and select [b]{TITLE}[/b].

Same reason I made All Legend. Put an L on that sword I always leave in the shop and suddenly I want to give it a swing. [url={ALL_LEGEND_URL}]Try All Legend[/url]

Supports Dead Cells Update {GAME_UPDATE}. The Workshop build cannot extend the King's Scepter's body-contact hit detection.

If a swing feels over the top or still seems short, drop the weapon name in the comments.

Triple Attack Speed edits the same weapon rows, so the two Workshop mods conflict. See GitHub for how to build a single pack with both effects.

[url={REPO_URL}]Source, build and tests on GitHub[/url]"""

COMBINED_TITLE = "Melee Range ×2 + Triple Attack Speed | 近战范围×2 + 三倍攻速"
COMBINED_DESCRIPTION = f"""近战命中范围 ×2，加上已订阅的「三倍攻速」。开新局时选择这个合并包。

Double melee reach with the subscribed Triple Attack Speed changes. Select this combined mod when starting a new run.

[url=https://steamcommunity.com/sharedfiles/filedetails/?id={TRIPLE_SPEED_ID}]三倍攻速 / Triple Attack Speed[/url]
[url={REPO_URL}]近战范围源码 / Melee range source[/url]"""


def vdf_string(value):
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def published_id(manifest):
    if manifest.exists():
        match = re.search(r'"publishedfileid"\s+"(\d+)"', manifest.read_text(encoding="utf-8"))
        if match is None:
            raise ValueError(f"Read the Workshop item ID from {manifest} before rebuilding.")
        return match[1]
    return "0"


def build(game_dir, output, item_id=None, *, speed_pak=None):
    manifest = output / "workshop.vdf"
    item_id = item_id if item_id is not None else published_id(manifest)
    if speed_pak is not None and item_id in (RANGE_ITEM_ID, TRIPLE_SPEED_ID):
        raise ValueError("Build the combined package in a separate upload directory.")
    preview = ROOT / "workshop-preview.png"
    if not preview.is_file():
        raise FileNotFoundError(preview)

    sheets = load_sheets(read_castledb(game_dir))
    title, description = TITLE, DESCRIPTION
    note = "v1.0.0 — Double data-driven melee reach / 近战数据判定范围翻倍"
    if speed_pak is None:
        overrides = changes(sheets)
    else:
        overrides = combine_speed_and_range(sheets, read_speed_rows(speed_pak))
        title, description = COMBINED_TITLE, COMBINED_DESCRIPTION
        note = "Combine melee range and triple attack speed / 合并近战范围和三倍攻速"
    if not overrides.get("weapon"):
        raise ValueError("The installed database has no melee hitboxes to patch.")
    pak = pack_rows(overrides)

    content = output / "content"
    content.mkdir(parents=True, exist_ok=True)
    extra = {entry.name for entry in content.iterdir()} - {"res.pak", "settings.json"}
    if extra:
        raise ValueError(f"Remove unrelated files from the upload directory: {', '.join(sorted(extra))}")
    (content / "res.pak").write_bytes(pak)
    settings = {"name": title, "category": "Gameplay", "visibility": "Public"}
    (content / "settings.json").write_text(json.dumps(settings, ensure_ascii=False) + "\n", encoding="utf-8")

    fields = {
        "appid": APP_ID,
        "publishedfileid": item_id,
        "contentfolder": str(content.resolve()),
        "previewfile": str(preview),
        "visibility": "0",
        "title": title,
        "description": description,
        "changenote": note,
    }
    lines = [f"\t{vdf_string(key)}\t{vdf_string(value)}" for key, value in fields.items()]
    manifest.write_text("\n".join(['"workshopitem"', "{", *lines, "}", ""]), encoding="utf-8")
    return manifest, {table: len(rows) for table, rows in overrides.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-dir", type=Path, default=DEFAULT_GAME, help=f"Steam game folder, tested on build {BUILD_ID}")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--published-id", help="Existing Steam Workshop item ID")
    speed = parser.add_mutually_exclusive_group()
    speed.add_argument("--with-triple-speed", action="store_true", help="Use the subscribed Triple Attack Speed pack")
    speed.add_argument("--speed-pak", type=Path, help="Path to the subscribed Triple Attack Speed res.pak")
    args = parser.parse_args()
    if args.published_id is not None and re.fullmatch(r"[1-9][0-9]*", args.published_id) is None:
        parser.error("--published-id must be a positive Steam Workshop item ID")
    game_dir = args.game_dir.expanduser()
    speed_pak = installed_speed_pak(game_dir) if args.with_triple_speed else args.speed_pak
    output = args.output or ROOT / "dist" / ("compatibility" if speed_pak else "workshop")
    try:
        if speed_pak is not None:
            speed_pak = speed_pak.expanduser()
            if not speed_pak.is_file():
                raise ValueError(f"Subscribe to Triple Attack Speed or supply its res.pak with --speed-pak: {speed_pak}")
        manifest, counts = build(game_dir, output.expanduser(), args.published_id, speed_pak=speed_pak)
    except (OSError, ValueError, KeyError, struct.error) as error:
        parser.exit(1, f"Build failed: {error}\n")
    print(f"{manifest}\n{counts}")


if __name__ == "__main__":
    main()
