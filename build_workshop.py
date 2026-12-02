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
COMBINED_TITLE = "Melee Range ×2 + Triple Attack Speed | 近战范围×2 + 三倍攻速"
RANGE_ITEM_ID = "3849121971"
COMBINED_ITEM_ID = "3849154719"
REPO_URL = "https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3"
WORKSHOP_URL = "https://steamcommunity.com/sharedfiles/filedetails/?id="
ALL_LEGEND_URL = WORKSHOP_URL + "3848574574"
DESCRIPTION = f"""[h2]简体中文[/h2]

[b]同一套装备玩腻了？[/b] 我进商店也总买那几把。平时嫌手短的武器，这回让它打两倍远，或者连攻速也提到三倍。想试试传奇词条，就开 All Legend，捡把带 L 的打一关。

[olist]
[*][url={WORKSHOP_URL}{RANGE_ITEM_ID}]近战攻击距离 ×2[/url]。先试这档。嫌指虎手短的话，退一步再出拳。
[*][url={WORKSHOP_URL}{COMBINED_ITEM_ID}]近战攻击距离 ×2 + 三倍攻速[/url]。范围够了还嫌慢，就换合并版。把以前嫌起手慢的那把大剑捡回来，打一整套试试。
[*]还不够爽？开着合并版再加 [url={ALL_LEGEND_URL}]All Legend · 全武器传奇[/url]（工坊 v0.3.0）。看看那把你老回收的武器，带了传奇词条好不好用。
[/olist]

近战连招每一段的命中范围都翻倍了。拿长矛试试隔多远还能戳到怪。震地之刃的地面冲击波和蛇牙的索敌距离也会变长。

[h3]为什么有两个版本？[/h3]

做完范围版，我想和「三倍攻速」一起玩，开新局才发现游戏会报冲突。两个 Mod 都改到了武器表里的 76 行。命中框和出手、收招时间是不同字段，游戏判冲突看的是整行。于是我把两边的改动装进一份包，勾一次就能打得又快又远。

攻速改动来自 [url={WORKSHOP_URL}{TRIPLE_SPEED_ID}]三倍攻速原作[/url]。

[h3]怎么用[/h3]

订阅你要玩的版本，在「选项 → 玩法」打开 Mod 界面。开一局普通模式，从两个近战版本中选一个勾上。

适用于《死亡细胞》Update {GAME_UPDATE}。国王权杖以身体接触命中，工坊版无法调整这段判定。

觉得哪把武器太离谱，或者发现哪一段连招没打远，欢迎在留言区报一下武器名。

[url={REPO_URL}]GitHub 源码、构建和测试[/url]

[h2]English[/h2]

[b]Tired of the same loadout?[/b] I keep buying the same few weapons too. Give the melee stuff you usually skip twice the reach. Throw in triple attack speed if you want faster swings, or run All Legend and see what drops with an L.

[olist]
[*][url={WORKSHOP_URL}{RANGE_ITEM_ID}]Melee Range ×2[/url]. Start here. Give the gauntlets another shot from a step back.
[*][url={WORKSHOP_URL}{COMBINED_ITEM_ID}]Melee Range ×2 + Triple Attack Speed[/url]. Want faster swings too? Switch to the combined version and see if you can finish a Broadsword combo now.
[*]Still want more? Add [url={ALL_LEGEND_URL}]All Legend[/url] (Workshop v0.3.0) alongside the combined version. See what that weapon you always recycle does with its legendary affix.
[/olist]

Every hit in a melee combo reaches twice as far. Pick up a spear and see how much of a gap you can poke across. Seismic Strike's ground wave and Snake Fangs' target search reach farther too.

[h3]Why are there two versions?[/h3]

After making the range mod, I tried running it with Triple Attack Speed and the game flagged a conflict. Both mods edit 76 of the same weapon rows. Hitboxes and attack timings are different fields, but Dead Cells checks for conflicts across the whole row. I put both changes in one pack so one tick in the mod menu gives you both effects.

Attack timings come from the [url={WORKSHOP_URL}{TRIPLE_SPEED_ID}]original Triple Attack Speed mod[/url].

[h3]How to use it[/h3]

Subscribe to the version you want, enable the mod menu in Gameplay options, then select one of the two melee versions when you start a new Normal Mode run.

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


def build(game_dir, output, item_id=None, *, speed_pak=None):
    manifest = output / "workshop.vdf"
    item_id = item_id if item_id is not None else published_id(manifest)
    if speed_pak is not None and item_id in (RANGE_ITEM_ID, TRIPLE_SPEED_ID):
        raise ValueError("Build the combined package in a separate upload directory.")
    preview = ROOT / ("compatibility-preview.png" if speed_pak is not None else "workshop-preview.png")
    if not preview.is_file():
        raise FileNotFoundError(preview)

    sheets = load_sheets(read_castledb(game_dir))
    title = TITLE
    note = "v1.0.0 — Double data-driven melee reach / 近战数据判定范围翻倍"
    if speed_pak is None:
        overrides = changes(sheets)
    else:
        overrides = combine_speed_and_range(sheets, read_speed_rows(speed_pak))
        title = COMBINED_TITLE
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
        "description": DESCRIPTION,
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
