# Dead Cells Attack Range ×2 / ×3 | 死亡细胞攻击范围模组

[简体中文](#简体中文) · [English](#english)

## 简体中文

**同一套装备玩腻了？** 指虎嫌手短，重剑嫌出手慢，最后又买回那把老熟人。先把手伸长一点，想打快了就加攻速，想看看平时回收的装备带 L 是什么样，就开 All Legend 打一关。

1. [攻击范围 ×2](#melee-range-x2)。先退半步，再试试那副指虎。
2. [攻击范围 ×2 + 三倍攻速](#melee-range-x2-attack-speed-x3)。距离够了还嫌慢，就捡把重剑打一整套。
3. [攻击范围 ×3](#attack-range-x3)。还想打得更远，换电鞭试试能从哪儿勾到怪。
4. [攻击范围 ×3 + 三倍攻速](#attack-range-x3-attack-speed-x3)。想站得远也想出手快，就开这档。
5. 挑一档范围，再加 [All Legend · 全武器传奇](https://github.com/alwinlin23/dead-cells-all-legend)（工坊 v0.3.0）。刷到带 L 的冷门武器，带它打一关再决定回不回收。

四个范围版都会按档位放大近战命中框和常规刀光。瓦尔蒙特长鞭的鞭梢、触手的伸出距离和晨星鞭的链长也一起放大。电鞭能从更远的地方索敌和连锁，闪电、火焰喷射和冰霜爆破的直接命中范围也拉远了。

死神镰刀第四击用的是专属特效。国王权杖靠身体接触命中。更新适用于《死亡细胞》Update 35.9，已用 macOS Steam 构建 `23762174` 验证。

在游戏「选项 → 玩法」开启 Mod 界面，开一局新的普通模式，选一个攻击范围版。带攻速的两档已包含原版三倍攻速数据。想刷传奇就同局再加 All Legend 工坊 v0.3.0。[三倍攻速原作](https://steamcommunity.com/sharedfiles/filedetails/?id=2901261637)

哪段连招还是手短，或者鞭子抽得太远，欢迎在工坊留言报武器名和第几击。

## English

**Tired of the same loadout?** The gauntlets feel too short, the Broadsword takes forever, and there I am buying the same weapon again. Give the stuff you skip more reach, throw in faster swings, or take an L drop through a biome with All Legend.

1. [Attack Range ×2](#melee-range-x2). Take a step back and give those gauntlets another shot.
2. [Attack Range ×2 + Triple Attack Speed](#melee-range-x2-attack-speed-x3). Got enough reach? Try getting a full Broadsword combo off this time.
3. [Attack Range ×3](#attack-range-x3). Want to stand even farther back? See what the Electric Whip can catch from there.
4. [Attack Range ×3 + Triple Attack Speed](#attack-range-x3-attack-speed-x3). Pick this one if you want the longest reach and faster swings.
5. Pick one range mod and add [All Legend](https://github.com/alwinlin23/dead-cells-all-legend) (Workshop v0.3.0). Give an L drop you'd usually recycle a whole biome first.

All four versions scale melee hitboxes and standard swing effects. Valmont's Whip gets a bigger tip-hit area, Tentacle reaches farther, and the Morning Star's chain gets longer. Electric Whip can find targets and chain farther. Lightning Bolt, Flamethrower and Ice Blast get more direct reach too.

Death's Scythe has a separate finisher effect. The King's Scepter checks body contact. Supports Dead Cells Update 35.9, tested on macOS Steam build `23762174`.

Turn on the mod interface in Gameplay options, start a new Normal Mode run, and select one range mod. The two combined versions already include the Triple Attack Speed timings. Add All Legend Workshop v0.3.0 in the same run to try legendary affixes. [Original Triple Attack Speed](https://steamcommunity.com/sharedfiles/filedetails/?id=2901261637)

If a whip feels ridiculous or a swing still feels short, drop the weapon name and combo hit in the Workshop comments.

<a name="melee-range-x2"></a>

## 攻击范围 ×2 / Attack Range ×2

[Steam 创意工坊 / Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3849121971) · [GitHub 下载 / Download](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3/releases/download/v1.1.0/attack-range-x2.zip)

<a name="melee-range-x2-attack-speed-x3"></a>

## 攻击范围 ×2 + 三倍攻速 / Attack Range ×2 + Triple Attack Speed

[Steam 创意工坊 / Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3849154719) · [GitHub 下载 / Download](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3/releases/download/v1.1.0/attack-range-x2-attack-speed-x3.zip)

<a name="attack-range-x3"></a>

## 攻击范围 ×3 / Attack Range ×3

[Steam 创意工坊 / Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3849425478) · [GitHub 下载 / Download](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3/releases/download/v1.1.0/attack-range-x3.zip)

<a name="attack-range-x3-attack-speed-x3"></a>

## 攻击范围 ×3 + 三倍攻速 / Attack Range ×3 + Triple Attack Speed

[Steam 创意工坊 / Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3849425535) · [GitHub 下载 / Download](https://github.com/alwinlin23/dead-cells-weapon-range-x2-attack-speed-x3/releases/download/v1.1.0/attack-range-x3-attack-speed-x3.zip)

## 构建和测试 / Build and test locally

Python 3.9+。脚本读取本机游戏 CastleDB，生成每个版本的 `res.pak` 和 SteamCMD 上传清单 `workshop.vdf`。带攻速的版本需要先订阅并下载「三倍攻速」原作，脚本把距离、特效和时间合在同一行。游戏按整行加载 Mod，所以同局只开一档。

The builder reads CastleDB from a local Steam installation. Each variant has its own `res.pak` and `workshop.vdf`. Subscribe to the original Triple Attack Speed mod before building a combined version. The builder puts reach, effects and timings in the same row because the game loads overrides by row.

| 版本 / Variant | 构建 / Build | 输出 / Output |
|---|---|---|
| ×2 | `python3 build_workshop.py --range 2` | `dist/workshop` |
| ×2 + Speed ×3 | `python3 build_workshop.py --range 2 --with-triple-speed` | `dist/compatibility` |
| ×3 | `python3 build_workshop.py --range 3` | `dist/range-x3` |
| ×3 + Speed ×3 | `python3 build_workshop.py --range 3 --with-triple-speed` | `dist/range-x3-speed-x3` |

```bash
python3 -m unittest discover -s tests -v
python3 tests/check_engine.py --range 2 --pak dist/workshop/content/res.pak
python3 tests/check_engine.py --range 2 --with-triple-speed --pak dist/compatibility/content/res.pak
python3 tests/check_engine.py --range 3 --pak dist/range-x3/content/res.pak
python3 tests/check_engine.py --range 3 --with-triple-speed --pak dist/range-x3-speed-x3/content/res.pak
```

游戏目录可用 `--game-dir` 指定，原攻速包可用 `--speed-pak` 指定。引擎检查在临时目录加载原版及工坊包，对照命中框与数据合并结果。

Use `--game-dir` for a different Steam library or `--speed-pak` to point to the original speed mod's archive. The native check compares stock hitboxes and Workshop row merges in a temporary directory.
