# Melee Weapon Range ×2 | 近战武器攻击范围×2

[简体中文](#简体中文) · [English](#english)

## 简体中文

差一格就能砍到？现在可以站远一点试试 😜

这个 Mod 把近战连招每一段的命中范围乘 2。开局铁剑横扫能打得更远，长矛能隔着更大的空隙戳中敌人，死神镰刀的挥砍也能扫到更远的目标。震地之刃的地面冲击波、蛇牙的索敌范围等部分近战武器效果也会变大。

1. 在 Steam 创意工坊订阅 **Melee Weapon Range ×2 | 近战武器攻击范围×2**。
2. 在「选项 → 玩法」开启 Mod 界面。
3. 开一局普通模式，在 Mod 列表里勾选它。

[去 Steam 创意工坊订阅](https://steamcommunity.com/sharedfiles/filedetails/?id=3849121971)

适用于《死亡细胞》Update 35.9。已用 macOS Steam 构建 `23762174` 核对近战连招的实际命中框。国王权杖以身体接触命中，其特殊判定由游戏代码控制。挥砍动画使用原来的动作，实际命中距离以游戏判定为准。

觉得哪把武器太离谱，或者哪一段连招没打远，欢迎在工坊留言时带上武器名。

## English

One step too far to land a hit? Try swinging from there anyway 😜

This mod doubles the hitbox reach of each melee combo strike. The starter sword sweeps farther, spears can poke across wider gaps, and Death's Scythe reaches enemies farther from the swing. It also extends selected melee effects, such as Seismic Strike's ground wave and Snake Fangs' target search.

1. Subscribe to **Melee Weapon Range ×2 | 近战武器攻击范围×2** on Steam Workshop.
2. Turn on the mod interface in Gameplay options.
3. Start a new Normal Mode run and select the mod.

[Subscribe on Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3849121971)

For Dead Cells Update 35.9. Melee hitbox geometry tested on macOS Steam build `23762174`. The King's Scepter uses a body-contact check defined in the game code. Swing animations use the original moves.

If a swing feels over the top or still seems short, drop the weapon name in the Workshop comments.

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
