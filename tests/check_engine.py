#!/usr/bin/env python3
"""Compare melee hitboxes through the original Dead Cells engine on macOS."""

import argparse
import hashlib
import math
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from range_data import (
    BUILD_ID, DEFAULT_GAME, changes, combine_speed_and_range, in_range_scope, installed_speed_pak,
    load_sheets, pack_rows, read_castledb, read_speed_rows,
)


CHECKED_BOOT = "3d0b4b5b0b297e42e312887fe4f3e781a1f459a84a543e839850a6511ecdd84e"
BOOT_START, BOOT_END = 0x1B8241, 0x1B83F6
DONE = "Weapon range checks completed"

# Register types and function references are specific to the SHA-checked build.
# Only the entry point in a temporary copy is replaced. The Workshop loader,
# inventory and Weapon/Area constructors execute the game's original code.
REGISTERS = (0, 13, 8, 3, 111, 7, 1276, 1277, 3376, 3377, 83, 323, 322, 37,
             11, 9, 485, 6, 1126, 1130, 48, 13, 82)
OP = {"int": 1, "string": 5, "null": 6, "global": 36, "field": 38, "set": 39,
      "if_true": 44, "dyn": 59, "cast": 64, "return": 67, "array": 77, "new": 82}


def index(value):
    if value < 128:
        return bytes([value])
    if value < 8192:
        return (0x8000 | value).to_bytes(2, "big")
    return (0xC0000000 | value).to_bytes(4, "big")


def read_index(data, offset):
    first = data[offset]
    if first < 128:
        return first, offset + 1
    size = 3 if first & 64 else 1
    end = offset + 1 + size
    return ((first & 31) << (8 * size)) | int.from_bytes(data[offset + 1:end], "big"), end


class Probe:
    def __init__(self, boot):
        self.boot = boot
        self.body = []
        counts = []
        offsets = [4]
        for _ in range(10):
            value, end = read_index(boot, offsets[-1])
            counts.append(value)
            offsets.append(end)
        _, int_count, float_count, str_count, *_ = counts
        self.int_ids = {value: pos for pos, (value,) in enumerate(
            struct.iter_unpack("<i", boot[offsets[-1]:offsets[-1] + int_count * 4])
        )}
        self.count_start, self.count_end = offsets[3:5]
        self.str_start = offsets[-1] + int_count * 4 + float_count * 8
        size, = struct.unpack_from("<I", boot, self.str_start)
        cursor = self.str_start + 4
        self.str_end = cursor + size
        self.strings = []
        for _ in range(str_count):
            length, self.str_end = read_index(boot, self.str_end)
            self.strings.append(boot[cursor:cursor + length])
            cursor += length + 1
        self.str_ids = {value: pos for pos, value in enumerate(self.strings)}

    def op(self, name, *values):
        self.body.append(bytes([OP[name]]) + b"".join(map(index, values)))

    def call(self, result, function, *args):
        header = index(result) + index(function)
        opcode = 24 + len(args)
        if len(args) > 4:
            opcode = 29
            header += bytes([len(args)])
        self.body.append(bytes([opcode]) + header + b"".join(map(index, args)))

    def integer(self, value):
        self.op("int", 3, self.int_ids[value])

    def string(self, value):
        encoded = value.encode("utf-8")
        if encoded not in self.str_ids:
            self.str_ids[encoded] = len(self.strings)
            self.strings.append(encoded)
        self.op("string", 2, self.str_ids[encoded])
        self.integer(len(encoded))
        self.call(1, 16, 2, 3)  # String.fromUTF8

    def load(self, use_mod):
        self.call(0, 6249)  # Boot.initLogSystem
        self.call(0, 6250)  # Boot.initRes
        self.string("data.cdb")
        self.op("null", 4)
        self.call(0, 5939, 1, 4)  # Data.loadFrom
        if use_mod:
            self.string("candidate.pak")
            self.op("global", 6, 1018)
            self.op("field", 7, 6, 5)  # ModManager.instance
            self.call(5, 6366, 7, 1)  # ModManager.loadModPak
            self.op("if_true", 5, 2)
            self.integer(1)
            self.call(0, 6449, 3)  # Sys.exit
            self.op("global", 8, 12076)
            self.op("field", 9, 8, 5)  # CDBManager.instance
            self.call(21, 31741, 9)  # CDBManager.getAlteredCDB
            self.string("merged.json")
            self.call(0, 34723, 1, 21)  # File.saveContent
            # Parse the merged JSON, the same path used at the start of a modded run.
            self.op("null", 4)
            self.call(0, 6108, 21, 4)  # Data.load

        # Initialize the normal debug flag map so Area can check its debug switch.
        self.op("global", 18, 492)
        self.op("new", 19)
        self.op("set", 18, 5, 19)
        self.op("new", 20)
        self.call(0, 303, 20)  # StringMap constructor
        self.op("set", 19, 35, 20)
        self.op("new", 11)  # A hero is needed as the relative hitbox origin.

    def weapon(self, item, strikes):
        self.string(item)
        self.call(0, 6412, 1)  # Print the item key.
        self.op("null", 22)
        self.call(10, 552, 1, 22)  # InventItem.create
        self.op("new", 12)
        self.call(0, 4903, 12, 11, 10)  # Base Weapon constructor
        self.op("field", 13, 12, 10)  # Weapon.areas
        self.op("field", 14, 13, 1)   # Underlying array
        for strike in strikes:
            self.integer(strike)
            self.op("array", 15, 14, 3)
            self.op("cast", 16, 15)
            for field in (1, 2, 3, 4):  # Area x, y, width and height
                self.op("field", 17, 16, field)
                self.op("dyn", 15, 17)
                self.call(1, 5883, 15)  # Std.string
                self.call(0, 6412, 1)

    def entry_point(self):
        self.string(DONE)
        self.call(0, 6412, 1)
        self.integer(0)
        self.call(0, 6449, 3)
        self.op("return", 0)
        strings = b"".join(value + b"\0" for value in self.strings)
        runs, rest = divmod(len(self.body) - 1, 15)
        debug = b"\x01\x0d" + (61 << 3).to_bytes(3, "little") + bytes([62]) * runs
        if rest:
            debug += bytes([2 | (rest << 2)])
        return b"".join((
            self.boot[:self.count_start], index(len(self.strings)), self.boot[self.count_end:self.str_start],
            struct.pack("<I", len(strings)), strings, b"".join(index(len(value)) for value in self.strings),
            self.boot[self.str_end:BOOT_START + 3], index(len(REGISTERS)), index(len(self.body)),
            b"".join(map(index, REGISTERS)), b"".join(self.body), debug, b"\0", self.boot[BOOT_END:],
        ))


def geometry(area, factor):
    width = 24 * area["width"]
    height = width if area["shape"] == 0 else 24 * area["height"]
    return tuple(value * factor for value in (
        width / 2 + 24 * area["offsetCaseX"], 24 * area["offsetCaseY"], width, height,
    ))


def same_json(actual, expected):
    # CastleDB reserializes decimal floats such as 2.7 * 3 as 8.1.
    if isinstance(expected, float) and type(actual) in (float, int):
        return math.isclose(actual, expected, abs_tol=1e-12, rel_tol=1e-12)
    if isinstance(expected, dict):
        return (isinstance(actual, dict) and actual.keys() == expected.keys()
                and all(same_json(actual[key], value) for key, value in expected.items()))
    if isinstance(expected, list):
        return (isinstance(actual, list) and len(actual) == len(expected)
                and all(same_json(a, b) for a, b in zip(actual, expected)))
    return actual == expected


def run(game, root, raw, boot, candidate, weapons, overrides, enabled):
    root.mkdir()
    (root / "logs").mkdir()
    (root / "save").mkdir()
    (root / "data.cdb").write_bytes(raw)
    if enabled:
        (root / "candidate.pak").write_bytes(candidate)
    probe = Probe(boot)
    probe.load(enabled)
    expected = {}
    for item, strikes, factor in weapons:
        if not strikes:
            continue
        probe.weapon(item, strikes)
        expected[item] = [value for area in strikes.values() for value in geometry(area, factor if enabled else 1)]

    for source in game.iterdir():
        if source.suffix in {".pak", ".dylib", ".hdll"} or source.name == "lang":
            (root / source.name).symlink_to(source)
    (root / "hlboot.dat").write_bytes(probe.entry_point())
    result = subprocess.run([str(game / "deadcells")], cwd=root, capture_output=True, text=True, timeout=45)
    lines = result.stdout.splitlines()
    if result.returncode or not lines or lines[-1] != DONE:
        raise ValueError((result.stdout + result.stderr)[-2400:])

    for item, wanted in expected.items():
        start = lines.index(item) + 1
        found = list(map(float, lines[start:start + len(wanted)]))
        if len(found) != len(wanted) or any(not math.isclose(a, b, abs_tol=1e-7) for a, b in zip(found, wanted)):
            raise ValueError(f"{item}: expected {wanted}, engine returned {found}")

    if enabled:
        merged = load_sheets((root / "merged.json").read_bytes())
        for table, key in (("item", "id"), ("weapon", "item")):
            rows = {row[key]: row for row in merged[table]["lines"] if key in row}
            for name, row in overrides.get(table, {}).items():
                for field, value in row.items():
                    if not field.startswith("__") and not same_json(rows[name].get(field), value):
                        raise ValueError(f"Workshop merge changed {table}/{name}/{field} unexpectedly")

    return len(expected), sum(len(values) // 4 for values in expected.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-dir", type=Path, default=DEFAULT_GAME)
    parser.add_argument("--range", type=int, choices=(2, 3), default=2, dest="multiplier")
    parser.add_argument("--pak", type=Path)
    speed = parser.add_mutually_exclusive_group()
    speed.add_argument("--with-triple-speed", action="store_true")
    speed.add_argument("--speed-pak", type=Path)
    args = parser.parse_args()
    game = args.game_dir.expanduser().resolve()
    speed_pak = installed_speed_pak(game) if args.with_triple_speed else args.speed_pak
    try:
        boot = (game / "hlboot.dat").read_bytes()
        if hashlib.sha256(boot).hexdigest() != CHECKED_BOOT:
            raise ValueError(f"Expected macOS Steam build {BUILD_ID}.")
        raw = read_castledb(game)
        sheets = load_sheets(raw)
        overrides = changes(sheets, args.multiplier)
        if speed_pak is not None:
            speed_pak = speed_pak.expanduser()
            speed_rows = read_speed_rows(speed_pak)
            overrides = combine_speed_and_range(sheets, speed_rows, args.multiplier)
        candidate = args.pak.read_bytes() if args.pak else pack_rows(overrides)
        groups = sheets["item"]["props"]["separatorTitles"]
        affected = {
            row["id"] for row in sheets["item"]["lines"]
            if in_range_scope(row["id"], groups[row["group"]])
        }
        weapons = [
            (row["item"], {i: strike["area"] for i, strike in enumerate(row["strikeChain"])
                           if strike["area"]["width"] > 0}, args.multiplier if row["item"] in affected else 1)
            for row in sheets["weapon"]["lines"]
            if row["item"] in affected or row["item"] in {"AlucardShield", "ThrowingCards"}
        ]
        with TemporaryDirectory(prefix="melee-range-test-") as work:
            root = Path(work)
            count, strikes = run(game, root / "vanilla", raw, boot, candidate, weapons, {}, False)
            print(f"vanilla: {strikes} hitboxes across {count} weapon rows passed")
            if speed_pak is not None:
                # Read the speed-only rows back through the engine as a separate control.
                speed_only = root / "speed-only"
                speed_weapons = [(item, strikes, 1) for item, strikes, _ in weapons]
                run(game, speed_only, raw, boot, speed_pak.read_bytes(), speed_weapons, speed_rows, True)
                merged_speed = load_sheets((speed_only / "merged.json").read_bytes())
                # Apply the range and swing effects to the rows loaded by the engine.
                for table, rows in changes(merged_speed, args.multiplier).items():
                    overrides[table].update(rows)
                print("speed-only: hitboxes and all subscribed weapon/item overrides passed")
            count, strikes = run(game, root / "workshop", raw, boot, candidate, weapons, overrides, True)
            print(f"workshop: {strikes} hitboxes across {count} weapon rows passed")
    except (ValueError, KeyError, OSError, struct.error, subprocess.SubprocessError) as error:
        parser.exit(1, f"Engine test failed: {error}\n")


if __name__ == "__main__":
    main()
