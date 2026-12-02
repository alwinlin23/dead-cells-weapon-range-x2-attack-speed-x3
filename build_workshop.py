#!/usr/bin/env python3
"""Build a Dead Cells attack-range package for Steam Workshop."""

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
REPO_URL = "https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3"
WORKSHOP_URL = "https://steamcommunity.com/sharedfiles/filedetails/?id="
ALL_LEGEND_ID = "3848574574"
VARIANT_DIRS = {
    (2, False): "workshop",
    (2, True): "compatibility",
    (3, False): "range-x3",
    (3, True): "range-x3-speed-x3",
}
WORKSHOP_IDS = {
    (2, False): "3849121971",
    (2, True): "3849154719",
    (3, False): "3849425478",
    (3, True): "3849425535",
}
VARIANT_ANCHORS = {
    (2, False): "melee-range-x2",
    (2, True): "melee-range-x2-attack-speed-x3",
    (3, False): "attack-range-x3",
    (3, True): "attack-range-x3-attack-speed-x3",
}
PREVIEWS = {
    (2, False): "workshop-preview.png",
    (2, True): "compatibility-preview.png",
    (3, False): "range-x3-preview.png",
    (3, True): "range-x3-speed-x3-preview.png",
}


def titles(multiplier, with_speed):
    zh = f"攻击范围 ×{multiplier}"
    en = f"Attack Range ×{multiplier}"
    if with_speed:
        zh += " + 三倍攻速"
        en += " + Triple Attack Speed"
    return zh, en


def workshop_link(item_id, label, fallback=None):
    url = f"{WORKSHOP_URL}{item_id}" if item_id != "0" else fallback
    return f"[url={url}]{label}[/url]" if url else label


def description(multiplier, with_speed):
    zh, en = titles(multiplier, with_speed)
    labels = [titles(*variant) for variant in VARIANT_DIRS]
    labels.append(("All Legend · 全武器传奇", "All Legend"))
    destinations = [(WORKSHOP_IDS[variant], f"{REPO_URL}#{VARIANT_ANCHORS[variant]}") for variant in VARIANT_DIRS]
    destinations.append((ALL_LEGEND_ID, None))
    links_zh = [workshop_link(item_id, label[0], url) for (item_id, url), label in zip(destinations, labels)]
    links_en = [workshop_link(item_id, label[1], url) for (item_id, url), label in zip(destinations, labels)]
    speed_zh = speed_en = ""
    if with_speed:
        speed_zh = f"\n\n攻速参数来自{workshop_link(TRIPLE_SPEED_ID, '「三倍攻速」原作')}。"
        speed_en = f"\n\nAttack timings come from the {workshop_link(TRIPLE_SPEED_ID, 'original Triple Attack Speed mod')}."
    return f"""[h2]简体中文[/h2]

[b]同一套装备玩腻了？[/b] 下把开 All Legend，挑把平时见了就回收的武器，试试带 L 是什么手感。指虎老差半步？开两倍攻击范围。重剑第三下还没砸出来就得滚？试试两倍攻击范围加三倍攻速。

[olist]
[*]{links_zh[0]}。先从这档试，拿把短手武器，站开点打。
[*]{links_zh[1]}。距离够了，就换把平常嫌慢的重武器试试。
[*]{links_zh[2]}。想再站远点就换这档，看看电鞭能隔多远连到下一只怪。
[*]{links_zh[3]}。站在怪堆外起手，试试一口气砸完一整套。
[*]{links_zh[4]}。选好一档范围后可以加上它，也能单开。刷到有意思的 L 装备，就围着它配一局。
[/olist]

[h3]{zh}[/h3]

近战命中框和常规刀光一起放大到 {multiplier} 倍。瓦尔蒙特的长鞭连鞭梢判定也一起放大，触手能甩得更远，晨星鞭的链子跟着变长。电鞭能从更远的地方索敌和连锁，闪电、火焰喷射和冰霜爆破的直接命中范围也拉远了。

死神镰刀第四击的专属刀光按原版尺寸绘制。国王权杖走身体接触判定。{speed_zh}

[h3]怎么开[/h3]

在「选项 → 玩法」打开 Mod 界面，开一局新的普通模式，从四档攻击范围里选一个。想试传奇词条，就在同一局叠加 All Legend v0.3.0。

适用于《死亡细胞》Update {GAME_UPDATE}。哪把鞭子抽得太远，或者哪段连招还是手短，在留言区报下武器名和第几击就行。

[url={REPO_URL}]GitHub 源码、构建和测试[/url]

[h2]English[/h2]

[b]Tired of the same loadout?[/b] Turn on All Legend. Pick a weapon you usually recycle and give its L version a biome. Keep whiffing with the gauntlets? Try double reach. If you're always rolling before the third Broadsword swing, try double reach with triple attack speed.

[olist]
[*]{links_en[0]}. Start here. Grab a short weapon and give yourself a little room to swing.
[*]{links_en[1]}. Once you have the reach, try a heavy weapon you normally pass up for being slow.
[*]{links_en[2]}. Want to stand farther back? See how far the Electric Whip can chain to the next mob.
[*]{links_en[3]}. Start outside the pack and see if you can get the whole combo off in one go.
[*]{links_en[4]}. Add it to any one range mod or play it on its own. Find an L drop you like and build the run around it.
[/olist]

[h3]{en}[/h3]

Melee hitboxes and standard swing effects are {multiplier} times their usual size. Valmont's Whip gets a bigger tip-hit area, Tentacle reaches farther, and the Morning Star's chain gets longer. Electric Whip can find targets and chain farther. Lightning Bolt, Flamethrower and Ice Blast get more direct reach too.

Death's Scythe uses the original effect size for its finisher. The King's Scepter checks body contact.{speed_en}

[h3]How to use it[/h3]

Turn on the mod interface in Gameplay options. Start a new Normal Mode run and pick one of the four range mods. Add All Legend v0.3.0 in the same run to try legendary affixes.

For Dead Cells Update {GAME_UPDATE}. If a whip feels ridiculous or a swing still feels short, drop the weapon name and combo hit in the comments.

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


def build(game_dir, output, item_id=None, *, speed_pak=None, multiplier=2):
    manifest = output / "workshop.vdf"
    item_id = item_id if item_id is not None else published_id(manifest)
    with_speed = speed_pak is not None
    variant = (multiplier, with_speed)
    other_mods = {TRIPLE_SPEED_ID, ALL_LEGEND_ID} | {
        value for key, value in WORKSHOP_IDS.items() if key != variant and value != "0"
    }
    if item_id in other_mods:
        raise ValueError("This Workshop item ID belongs to a different mod variant.")
    preview = ROOT / PREVIEWS[variant]
    if not preview.is_file():
        raise FileNotFoundError(preview)

    sheets = load_sheets(read_castledb(game_dir))
    if with_speed:
        overrides = combine_speed_and_range(sheets, read_speed_rows(speed_pak), multiplier)
    else:
        overrides = changes(sheets, multiplier)
    if not overrides.get("weapon"):
        raise ValueError("The installed database has no supported weapons to patch.")
    zh, en = titles(*variant)
    title = f"{en} | {zh}"
    summary = description(*variant)
    if len(summary.encode("utf-8")) >= 8000:
        raise ValueError("The Workshop description exceeds Steam's UTF-8 size limit.")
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
        "description": summary,
        "changenote": f"{en} with scaled swings and whips / {zh}，同步放大刀光和鞭类范围",
    }
    lines = [f"\t{vdf_string(key)}\t{vdf_string(value)}" for key, value in fields.items()]
    manifest.write_text("\n".join(['"workshopitem"', "{", *lines, "}", ""]), encoding="utf-8")
    return manifest, {table: len(rows) for table, rows in overrides.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-dir", type=Path, default=DEFAULT_GAME, help=f"Steam game folder, tested on build {BUILD_ID}")
    parser.add_argument("--range", type=int, choices=(2, 3), default=2, dest="multiplier")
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
    output = args.output or ROOT / "dist" / VARIANT_DIRS[args.multiplier, speed_pak is not None]
    try:
        if speed_pak is not None:
            speed_pak = speed_pak.expanduser()
            if not speed_pak.is_file():
                raise ValueError(f"Subscribe to Triple Attack Speed or supply its res.pak with --speed-pak: {speed_pak}")
        manifest, counts = build(
            game_dir, output.expanduser(), args.published_id, speed_pak=speed_pak, multiplier=args.multiplier,
        )
    except (OSError, ValueError, KeyError, struct.error) as error:
        parser.exit(1, f"Build failed: {error}\n")
    print(f"{manifest}\n{counts}")


if __name__ == "__main__":
    main()
