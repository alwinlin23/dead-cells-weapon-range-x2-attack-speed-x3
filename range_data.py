"""Build Dead Cells CastleDB row overrides from an installed copy of the game."""

from copy import deepcopy
import json
from pathlib import Path
import struct
import zlib


APP_ID = "588650"
BUILD_ID = "23762174"
GAME_UPDATE = "35.9"
DEFAULT_GAME = Path.home() / "Library/Application Support/Steam/steamapps/common/Dead Cells"
TRIPLE_SPEED_ID = "2901261637"

# CDB groups these weapons under Ranged. They hit directly with an area or by
# targeting an enemy in reach. Projectile travel is controlled separately.
DIRECT_RANGED = {"LightningWhip", "Lightning", "FlameThrower", "Freeze"}

# The same generic field names are used for crit conditions, angles and timing.
# Only include fields that the corresponding weapon reads as a spatial distance.
ITEM_DISTANCES = {
    "LightningWhip": ("range",),
    "SnakeFang": ("range", "width"),
    "Starfury": ("range",),
    "TickScytheLeft": ("distance",),
    "TickScytheRight": ("distance",),
    "TPSword": ("range", "width"),
    "VampireKiller": ("range",),
}
STRIKE_DISTANCES = {
    "Burner": ("range",),
    "ExplosiveCrossBowOffHand": ("range",),
    "LightningWhip": ("range",),
    "SismicBlade": ("range",),
    "TentacleWhip": ("range",),
    "Whip": ("range",),
    "WiggleWhip": ("range",),
}

# LightningWhip.getNextTarget adds three cells to the radius for the first
# target and every jump. Scale the full search radius, then subtract that bonus.
LIGHTNING_SEARCH_BONUS = 3


def in_range_scope(item, group):
    return group == "Melee" or item in DIRECT_RANGED


def read_castledb(game_dir):
    """Extract data.cdb without unpacking the other assets in res.pak."""
    with (game_dir / "res.pak").open("rb") as archive:
        magic, header_size, payload_size = struct.unpack("<4sII", archive.read(12))
        if magic not in (b"PAK\x00", b"PAK\x01") or not 16 < header_size < 64 * 1024 * 1024:
            raise ValueError("Unrecognized Dead Cells res.pak header.")
        directory = archive.read(header_size - 12)
        entry = b"\x08data.cdb\x00"
        if directory.count(entry) != 1 or not directory.endswith(b"DATA"):
            raise ValueError("Could not locate data.cdb in the game archive.")

        offset, size, checksum = struct.unpack_from("<III", directory, directory.index(entry) + len(entry))
        if size == 0 or offset + size > payload_size:
            raise ValueError("Invalid data.cdb range in res.pak.")
        archive.seek(header_size + offset)
        raw = archive.read(size)
        if len(raw) != size or zlib.adler32(raw) != checksum:
            raise ValueError("The CastleDB checksum did not match.")
        return raw


def load_sheets(raw):
    return {sheet["name"]: sheet for sheet in json.loads(raw)["sheets"]}


def installed_speed_pak(game_dir):
    steamapps = game_dir.resolve().parent.parent
    return steamapps / "workshop" / "content" / APP_ID / TRIPLE_SPEED_ID / "res.pak"


def read_speed_rows(path):
    """Read the subscribed speed mod's weapon and item overrides."""
    archive = path.read_bytes()
    magic, start, size = struct.unpack_from("<4sII", archive)
    if magic not in (b"PAK\x00", b"PAK\x01") or not 16 < start <= len(archive):
        raise ValueError("Invalid attack speed PAK header.")
    if start + size != len(archive) or archive[start - 4:start] != b"DATA":
        raise ValueError("Invalid attack speed PAK size.")
    directory = archive[12:start - 4]
    cursor = 0
    rows = {}

    def read_entry(parent):
        nonlocal cursor
        if cursor >= len(directory):
            raise ValueError("Truncated attack speed PAK directory.")
        end = cursor + directory[cursor] + 1
        if end >= len(directory):
            raise ValueError("Truncated attack speed PAK entry.")
        name = directory[cursor + 1:end].decode("utf-8")
        kind = directory[end]
        cursor = end + 1
        path_parts = (*parent, name)
        if kind == 1 and len(path_parts) <= 3:
            count, = struct.unpack_from("<I", directory, cursor)
            cursor += 4
            for _ in range(count):
                read_entry(path_parts)
            return

        if not (
            kind == 0 and len(path_parts) == 4
            and path_parts[:2] == ("", "data.cdb_")
            and path_parts[2] in ("weapon", "item") and name.endswith(".json")
        ):
            raise ValueError(f"Unexpected attack speed PAK entry: {'/'.join(path_parts)}")
        offset, length, checksum = struct.unpack_from("<III", directory, cursor)
        cursor += 12
        payload = archive[start + offset:start + offset + length]
        if len(payload) != length or zlib.adler32(payload) != checksum:
            raise ValueError(f"Invalid attack speed PAK payload: {name}")

        table = path_parts[2]
        key = name[:-5]
        row = json.loads(payload)
        table_rows = rows.setdefault(table, {})
        id_field = "item" if table == "weapon" else "id"
        if not isinstance(row, dict) or row.get(id_field) != key or key in table_rows:
            raise ValueError(f"Invalid or duplicate attack speed row: {table}/{key}")
        table_rows[key] = row

    read_entry(())
    if cursor != len(directory) or not rows.get("weapon"):
        raise ValueError("The attack speed PAK is missing its weapon rows.")
    return rows


def combine_speed_and_range(sheets, speed_rows, multiplier=2):
    """Scale reach and attack effects in the speed-adjusted rows."""
    effective = sheets.copy()
    for table, overrides in speed_rows.items():
        sheet = sheets[table]
        id_field = "item" if table == "weapon" else "id"
        originals = sheet["lines"]
        unknown = overrides.keys() - {row.get(id_field) for row in originals}
        if unknown:
            raise ValueError(f"Attack speed rows missing from the game: {table}/{', '.join(sorted(unknown))}")
        effective[table] = {**sheet, "lines": [overrides.get(row.get(id_field), row) for row in originals]}

    # Both changes must share a single row when they affect the same weapon.
    combined = {table: rows.copy() for table, rows in speed_rows.items()}
    for table, rows in changes(effective, multiplier).items():
        combined.setdefault(table, {}).update(rows)
    return combined


def scale_fields(row, fields, multiplier, bonus=0):
    for key in fields:
        if key in row:
            row[key] = (row[key] + bonus) * multiplier - bonus


def changes(sheets, multiplier=2):
    """Return changed rows, with their CastleDB merge metadata."""
    item_sheet = sheets["item"]
    groups = item_sheet["props"]["separatorTitles"]
    items = {
        row["id"]: (index, row) for index, row in enumerate(item_sheet["lines"])
        if in_range_scope(row["id"], groups[row["group"]])
    }
    output = {"weapon": {}, "item": {}}

    for index, original in enumerate(sheets["weapon"]["lines"]):
        item = original.get("item")
        if item not in items:
            continue
        row = deepcopy(original)
        bonus = LIGHTNING_SEARCH_BONUS if item == "LightningWhip" else 0
        for strike in row["strikeChain"]:
            area = strike["area"]
            if area["width"] > 0:
                # The engine anchors areas at half their width plus offsetCaseX.
                # Scale the offset from the facing origin by the same factor.
                scale_fields(area, ("width", "offsetCaseX", "offsetCaseY"), multiplier)
                if area["shape"] == 1:  # Rectangle. A circle takes its size from width.
                    scale_fields(area, ("height",), multiplier)
                if strike.get("fxId"):
                    # The renderer positions the swing sprite separately from the hitbox.
                    fx = strike.get("fxProps") or {}
                    fx["fxScale"] = [value * multiplier for value in (fx.get("fxScale") or (1, 1))]
                    if fx.get("fxOffset") is not None:
                        fx["fxOffset"] = [value * multiplier for value in fx["fxOffset"]]
                    strike["fxProps"] = fx
            scale_fields(strike["props"], STRIKE_DISTANCES.get(item, ()), multiplier, bonus)
        if row != original:
            # The ungrouped weapon sheet uses its item reference as the row key.
            output["weapon"][item] = with_index(row, index)

    for item, fields in ITEM_DISTANCES.items():
        if item not in items:
            continue
        index, original = items[item]
        row = deepcopy(original)
        bonus = LIGHTNING_SEARCH_BONUS if item == "LightningWhip" else 0
        scale_fields(row["props"], fields, multiplier, bonus)
        if row != original:
            output["item"][item] = with_index(row, index, row["group"], groups[row["group"]])

    return {table: rows for table, rows in output.items() if rows}


def with_index(row, index, group=-1, group_name=""):
    return {
        **row,
        "__separator_group_ID": group,
        "__separator_group_Name": group_name,
        "__original_Index": index,
    }


def pack_rows(overrides):
    """Write a Workshop PAK containing only data.cdb_/<sheet>/<key>.json."""
    data = bytearray()
    directory = bytearray(b"\x00\x01" + struct.pack("<I", 1))
    directory.extend(b"\x09data.cdb_\x01" + struct.pack("<I", len(overrides)))
    for sheet, rows in overrides.items():
        name = sheet.encode("utf-8")
        directory.extend(bytes([len(name)]) + name + b"\x01" + struct.pack("<I", len(rows)))
        for key, row in rows.items():
            payload = json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            filename = (key + ".json").encode("utf-8")
            directory.extend(bytes([len(filename)]) + filename + b"\x00")
            directory.extend(struct.pack("<III", len(data), len(payload), zlib.adler32(payload)))
            data.extend(payload)

    header = struct.pack("<4sII", b"PAK\x00", 16 + len(directory), len(data))
    return header + directory + b"DATA" + data
