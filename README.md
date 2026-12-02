# Melee Range ×2 + Triple Attack Speed | 近战范围×2 + 三倍攻速

[简体中文](#简体中文) · [English](#english)

## 简体中文

**同一套装备玩腻了？** 我进商店也总买那几把。平时嫌手短的武器，这回让它打两倍远，或者连攻速也提到三倍。想试试传奇词条，就开 All Legend，捡把带 L 的打一关。

1. [近战攻击距离 ×2](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3#melee-range-x2)。先试这档。嫌指虎手短的话，退一步再出拳。
2. [近战攻击距离 ×2 + 三倍攻速](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3#melee-range-x2-attack-speed-x3)。范围够了还嫌慢，就换合并版。把以前嫌起手慢的那把大剑捡回来，打一整套试试。
3. 还不够爽？开着合并版再加 [All Legend · 全武器传奇](https://github.com/alwinlin23/dead-cells-all-legend)（工坊 v0.3.0）。看看那把你老回收的武器，带了传奇词条好不好用。

近战连招每一段的命中范围都翻倍了。拿长矛试试隔多远还能戳到怪。震地之刃的地面冲击波和蛇牙的索敌距离也会变长。

### 怎么用

1. 在 Steam 创意工坊订阅你要的版本。
2. 在「选项 → 玩法」开启 Mod 界面。
3. 开一局普通模式，从两个近战版本中选一个勾上。

[近战范围 ×2](https://steamcommunity.com/sharedfiles/filedetails/?id=3849121971) · [近战范围 ×2 + 三倍攻速](https://steamcommunity.com/sharedfiles/filedetails/?id=3849154719)

适用于《死亡细胞》Update 35.9。已用 macOS Steam 构建 `23762174` 核对近战连招的实际命中框。国王权杖以身体接触命中，其特殊判定由游戏代码控制。挥砍动画使用原来的动作，实际命中距离以游戏判定为准。

觉得哪把武器太离谱，或者哪一段连招没打远，欢迎在工坊留言时带上武器名。

## English

**Tired of the same loadout?** I keep buying the same few weapons too. Give the melee stuff you usually skip twice the reach. Throw in triple attack speed if you want faster swings, or run All Legend and see what drops with an L.

1. [Melee Range ×2](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3#melee-range-x2). Start here. Give the gauntlets another shot from a step back.
2. [Melee Range ×2 + Triple Attack Speed](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3#melee-range-x2-attack-speed-x3). Want faster swings too? Switch to the combined version and see if you can finish a Broadsword combo now.
3. Still want more? Add [All Legend](https://github.com/alwinlin23/dead-cells-all-legend) (Workshop v0.3.0) alongside the combined version. See what that weapon you always recycle does with its legendary affix.

Every hit in a melee combo reaches twice as far. Pick up a spear and see how much of a gap you can poke across. Seismic Strike's ground wave and Snake Fangs' target search reach farther too.

### How to use it

1. Subscribe to the version you want on Steam Workshop.
2. Turn on the mod interface in Gameplay options.
3. Start a new Normal Mode run and select one of the two melee versions.

[Melee Range ×2](https://steamcommunity.com/sharedfiles/filedetails/?id=3849121971) · [Melee Range ×2 + Triple Attack Speed](https://steamcommunity.com/sharedfiles/filedetails/?id=3849154719)

For Dead Cells Update 35.9. Melee hitbox geometry tested on macOS Steam build `23762174`. The King's Scepter uses a body-contact check defined in the game code. Swing animations use the original moves.

If a swing feels over the top or still seems short, drop the weapon name in the Workshop comments.

<a name="melee-range-x2"></a>

## 近战范围 ×2 / Melee Range ×2

[范围版 Steam 工坊 / Range-only version on Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3849121971)

<a name="melee-range-x2-attack-speed-x3"></a>

## 三倍攻速兼容 / Triple Attack Speed compatibility

[合并版 Steam 工坊 / Combined version on Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3849154719)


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
