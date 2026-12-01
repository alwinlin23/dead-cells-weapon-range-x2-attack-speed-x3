# Melee Range ×2 + Triple Attack Speed | 近战范围×2 + 三倍攻速

[简体中文](#简体中文) · [English](#english)

## 简体中文

又拿回那套老装备了？换个攻击范围试试。

商店刷出指虎，嫌手短，看一眼就走。碰上用惯的那把，又顺手买了。我做这个 Mod 就是想看看，平时懒得捡的武器，打远一点会不会更顺手。

近战连招每一段的命中范围都翻倍了。指虎可以站开一点打，拿长矛就试试隔多远还能戳到怪。下回掉了把平时会回收的武器，先带它过一张图。震地之刃的地面冲击波和蛇牙的索敌距离也会变长。

1. 在 Steam 创意工坊订阅你要的版本。
2. 在「选项 → 玩法」开启 Mod 界面。
3. 开一局普通模式，在 Mod 列表里只勾选你要玩的版本。

[近战范围 ×2](https://steamcommunity.com/sharedfiles/filedetails/?id=3849121971) · [近战范围 ×2 + 三倍攻速](https://steamcommunity.com/sharedfiles/filedetails/?id=3849154719)

做 All Legend 也是这个想法。商店里那把一直没买过的剑，挂了个 `L`，说不定就想买下来砍两下。[试试 All Legend · 全武器传奇](https://steamcommunity.com/sharedfiles/filedetails/?id=3848574574)

适用于《死亡细胞》Update 35.9。已用 macOS Steam 构建 `23762174` 核对近战连招的实际命中框。国王权杖以身体接触命中，其特殊判定由游戏代码控制。挥砍动画使用原来的动作，实际命中距离以游戏判定为准。

觉得哪把武器太离谱，或者哪一段连招没打远，欢迎在工坊留言时带上武器名。

## English

Back to the same old loadout? Try giving melee twice the reach.

Gauntlets in the shop? Too short. Then I spot the weapon I always use and buy it again. I wanted to see if a bit more reach would get me to pick up something different.

Each hit in a melee combo reaches twice as far. Try the gauntlets from a step back, or see how much of a gap you can poke across with a spear. Next time a weapon you'd usually recycle drops, take it through a biome first. Seismic Strike's ground wave and Snake Fangs' target search reach farther too.

1. Subscribe to the version you want on Steam Workshop.
2. Turn on the mod interface in Gameplay options.
3. Start a new Normal Mode run and select that version on its own.

[Melee Range ×2](https://steamcommunity.com/sharedfiles/filedetails/?id=3849121971) · [Melee Range ×2 + Triple Attack Speed](https://steamcommunity.com/sharedfiles/filedetails/?id=3849154719)

Same reason I made All Legend. Put an `L` on that sword I always leave in the shop and suddenly I want to give it a swing. [Try All Legend](https://steamcommunity.com/sharedfiles/filedetails/?id=3848574574)

For Dead Cells Update 35.9. Melee hitbox geometry tested on macOS Steam build `23762174`. The King's Scepter uses a body-contact check defined in the game code. Swing animations use the original moves.

If a swing feels over the top or still seems short, drop the weapon name in the Workshop comments.

## 三倍攻速兼容 / Triple Attack Speed compatibility

做完范围版，我想和「三倍攻速」一起玩，开新局才发现游戏会报冲突。两个 Mod 都改到了武器表里的 76 行。命中框和出手、收招时间是不同字段，游戏判冲突看的是整行。于是我把两边的改动装进一份包，勾一次就能打得又快又远。[三倍攻速原作 · Steam 工坊](https://steamcommunity.com/sharedfiles/filedetails/?id=2901261637)

After making the range mod, I tried running it with Triple Attack Speed and the game flagged a conflict. Both mods edit 76 of the same weapon rows. Hitboxes and attack timings are different fields, but Dead Cells checks for conflicts across the whole row. The combined version packs both effects into a single item. [Original Triple Attack Speed on Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=2901261637)

如果想自己构建合并包，先让 Steam 下载「三倍攻速」原版。脚本读取本机的攻速数据，再把近战命中范围翻倍。

To build your own combined pack, let Steam download the original Triple Attack Speed mod first. The builder reads the installed speed data and doubles melee reach on top.

```bash
python3 build_workshop.py --with-triple-speed
python3 tests/check_engine.py --with-triple-speed --pak dist/compatibility/content/res.pak
```

合并包在 `dist/compatibility/content`。如果攻速包在另一个 Steam 库，两个命令都可以用 `--speed-pak "/path/to/2901261637/res.pak"` 指定文件，替代 `--with-triple-speed`。

The combined pack is in `dist/compatibility/content`. If your subscribed mod is in a different Steam library, use `--speed-pak "/path/to/2901261637/res.pak"` in both commands in place of `--with-triple-speed`.

## 本地构建和测试 / Local build and tests

Python 3.9+。构建脚本从本机的 `res.pak` 读取 CastleDB，只打包近战连招和部分近战特效的覆盖行。`weapon` 表用装备 ID 合并各段连招。长方形命中框缩放长宽，圆形命中框缩放直径，并按角色原点缩放偏移量。源码仓库只包含构建和测试所需文件。

The builder reads CastleDB from a local installation and packs the edited melee rows. Weapon rows are keyed by item ID. Rectangles scale in both dimensions, circles scale by diameter, and each hitbox offset scales from the player's origin.

```bash
python3 build_workshop.py
python3 -m unittest discover -s tests -v
python3 tests/check_engine.py --pak dist/workshop/content/res.pak
```

游戏不在默认 Steam 库时，给构建和引擎测试命令加 `--game-dir "/path/to/Dead Cells"`。引擎测试需要上述 macOS 构建，对照原版与工坊包加载后的命中框，在临时目录运行。

Use `--game-dir "/path/to/Dead Cells"` if the game is in a different library. The engine test requires the macOS build above. It compares vanilla and modded hitbox geometry in a temporary directory.

SteamCMD 上传清单 / SteamCMD upload manifest `dist/workshop/workshop.vdf`.
