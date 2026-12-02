# Dead Cells Attack Range ×2 / ×3 | 死亡细胞攻击范围模组

[简体中文](#简体中文) · [English](#english)

## 简体中文

**同一套装备玩腻了？** 下把开 All Legend，挑把平时见了就回收的武器，试试带 L 是什么手感。指虎老差半步？开两倍攻击范围。重剑第三下还没砸出来就得滚？试试两倍攻击范围加三倍攻速。

1. [攻击范围 ×2](#melee-range-x2)。先从这档试，拿把短手武器，站开点打。
2. [攻击范围 ×2 + 三倍攻速](#melee-range-x2-attack-speed-x3)。距离够了，就换把平常嫌慢的重武器试试。
3. [攻击范围 ×3](#attack-range-x3)。想再站远点就换这档，看看电鞭能隔多远连到下一只怪。
4. [攻击范围 ×3 + 三倍攻速](#attack-range-x3-attack-speed-x3)。站在怪堆外起手，试试一口气砸完一整套。
5. [All Legend · 全武器传奇](https://github.com/alwinlin23/dead-cells-all-legend)。选好一档范围后可以加上它，也能单开。刷到有意思的 L 装备，就围着它配一局。

四个范围版都会按档位放大近战命中框和常规刀光。瓦尔蒙特长鞭的鞭梢、触手的伸出距离和晨星鞭的链长也一起放大。电鞭能从更远的地方索敌和连锁，闪电、火焰喷射和冰霜爆破的直接命中范围也拉远了。

死神镰刀第四击用的是专属特效。国王权杖靠身体接触命中。更新适用于《死亡细胞》Update 35.9，已用 macOS Steam 构建 `23762174` 验证。

在游戏「选项 → 玩法」开启 Mod 界面，开一局新的普通模式，选一个攻击范围版。带攻速的两档已包含原版三倍攻速数据。想刷传奇就同局再加 All Legend 工坊 v0.3.0。[三倍攻速原作](https://steamcommunity.com/sharedfiles/filedetails/?id=2901261637)

哪段连招还是手短，或者鞭子抽得太远，欢迎在工坊留言报武器名和第几击。

## English

**Tired of the same loadout?** Turn on All Legend. Pick a weapon you usually recycle and give its L version a biome. Keep whiffing with the gauntlets? Try double reach. If you're always rolling before the third Broadsword swing, try double reach with triple attack speed.

1. [Attack Range ×2](#melee-range-x2). Start here. Grab a short weapon and give yourself a little room to swing.
2. [Attack Range ×2 + Triple Attack Speed](#melee-range-x2-attack-speed-x3). Once you have the reach, try a heavy weapon you normally pass up for being slow.
3. [Attack Range ×3](#attack-range-x3). Want to stand farther back? See how far the Electric Whip can chain to the next mob.
4. [Attack Range ×3 + Triple Attack Speed](#attack-range-x3-attack-speed-x3). Start outside the pack and see if you can get the whole combo off in one go.
5. [All Legend](https://github.com/alwinlin23/dead-cells-all-legend). Add it to any one range mod or play it on its own. Find an L drop you like and build the run around it.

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
