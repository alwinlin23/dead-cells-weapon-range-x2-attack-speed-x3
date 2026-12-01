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

# The same generic field names are used for crit conditions, angles and timing.
# Only include fields that the corresponding weapon reads as a spatial distance.
ITEM_DISTANCES = {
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
    "SismicBlade": ("range",),
    "TentacleWhip": ("range",),
    "WiggleWhip": ("range",),
}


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


def scale_fields(row, fields):
    for key in fields:
        if key in row:
            row[key] *= 2


def changes(sheets):
    """Return changed rows, with their CastleDB merge metadata."""
    item_sheet = sheets["item"]
    groups = item_sheet["props"]["separatorTitles"]
    items = {
        row["id"]: (index, row) for index, row in enumerate(item_sheet["lines"])
        if groups[row["group"]] == "Melee"
    }
    output = {"weapon": {}, "item": {}}

    for index, original in enumerate(sheets["weapon"]["lines"]):
        item = original.get("item")
        if item not in items:
            continue
        row = deepcopy(original)
        for strike in row["strikeChain"]:
            area = strike["area"]
            if area["width"] > 0:
                # The engine anchors areas at half their width plus offsetCaseX.
                # Scaling the offset too doubles the reach from the facing origin.
                scale_fields(area, ("width", "offsetCaseX", "offsetCaseY"))
                if area["shape"] == 1:  # Rectangle. A circle takes its size from width.
                    scale_fields(area, ("height",))
            scale_fields(strike["props"], STRIKE_DISTANCES.get(item, ()))
        if row != original:
            # The ungrouped weapon sheet uses its item reference as the row key.
            output["weapon"][item] = with_index(row, index)

    for item, fields in ITEM_DISTANCES.items():
        if item not in items:
            continue
        index, original = items[item]
        row = deepcopy(original)
        scale_fields(row["props"], fields)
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
