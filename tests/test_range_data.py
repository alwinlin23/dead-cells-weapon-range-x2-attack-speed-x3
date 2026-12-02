import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from range_data import changes, combine_speed_and_range, pack_rows, read_castledb, read_speed_rows, with_index


def strike(width, height, shape, x=0, y=0, **props):
    return {"area": {"width": width, "height": height, "shape": shape,
                     "offsetCaseX": x, "offsetCaseY": y}, "props": props, "power": [25], "charge": 0.3}


class RangeDataTest(unittest.TestCase):
    def setUp(self):
        self.game = {
            "item": {
                "props": {"separatorTitles": ["Melee", "Ranged", "Shield", "Power"]},
                "lines": [
                    {"id": "SismicBlade", "group": 0, "props": {}},
                    {"id": "SnakeFang", "group": 0, "props": {"range": 6, "width": 6, "distance": 3}},
                    {"id": "FastBow", "group": 1, "props": {"range": 8}},
                    {"id": "AreaShield", "group": 2, "props": {"range": 10}},
                    {"id": "FlyingSword", "group": 3, "props": {}},
                ],
            },
            "weapon": {"lines": [
                {"item": "SismicBlade", "strikeChain": [
                    strike(3, 0, 0, 0.3, -0.5, range=9, speed=0.4),
                    strike(4, 2, 1, -1.25, 0.5, range=0, limit=5),
                    strike(0, 0, 1),
                ]},
                *({"item": key, "strikeChain": [strike(4, 2, 1, range=7)]}
                  for key in ("SnakeFang", "FastBow", "AreaShield", "FlyingSword")),
            ]},
        }

    def test_strike_geometry_and_explicit_secondary_range(self):
        rows = changes(self.game)["weapon"]
        circle, rect, empty = rows["SismicBlade"]["strikeChain"]
        self.assertEqual(circle, strike(6, 0, 0, 0.6, -1, range=18, speed=0.4))
        self.assertEqual(rect, strike(8, 4, 1, -2.5, 1, range=0, limit=5))
        self.assertEqual(empty, strike(0, 0, 1))
        self.assertEqual(self.game["weapon"]["lines"][0]["strikeChain"][0], strike(3, 0, 0, 0.3, -0.5, range=9, speed=0.4))

    def test_scope_and_merge_keys(self):
        edited = changes(self.game)
        self.assertEqual(set(edited["weapon"]), {"SismicBlade", "SnakeFang"})
        self.assertEqual(set(edited["item"]), {"SnakeFang"})
        self.assertEqual(edited["weapon"]["SismicBlade"]["__separator_group_ID"], -1)
        self.assertEqual(edited["item"]["SnakeFang"]["__original_Index"], 1)
        self.assertEqual(edited["item"]["SnakeFang"]["props"], {"range": 12, "width": 12, "distance": 3})
        self.assertEqual(edited["weapon"]["SnakeFang"]["strikeChain"][0]["props"], {"range": 7})

    def test_archive_header_and_size(self):
        pak = pack_rows(changes(self.game))
        magic, header_size, size = struct.unpack_from("<4sII", pak)
        self.assertEqual(magic, b"PAK\x00")
        self.assertEqual(len(pak), header_size + size)
        self.assertEqual(pak[header_size - 4:header_size], b"DATA")
        self.assertIn(b"\x10SismicBlade.json\x00", pak[:header_size])
        self.assertNotIn(b"FastBow", pak)

    def test_combined_pack_keeps_speed_rows_and_scales_melee_distance_and_swing(self):
        sword = with_index({"item": "SismicBlade", "strikeChain": [
            {**strike(3, 0, 0, 0.3, -0.5, range=9, speed=0.4),
             "charge": 0.1, "animSpd": 2, "hitFrame": 4, "lockCtrlAfter": 0.04,
             "fxId": "fastSwing",
             "fxProps": {"fxScale": [1.2, 0.75], "fxOffset": [5, -10], "fxStartFrame": 2}},
        ]}, 0)
        bow = with_index({"item": "FastBow", "strikeChain": [
            {**strike(4, 2, 1, range=7), "charge": 0.1, "fxId": "arrow",
             "fxProps": {"fxScale": [1, 1]}},
        ]}, 2)
        bow_item = with_index({"id": "FastBow", "group": 1, "props": {"range": 8},
                               "commonProps": {"reloadTime": 0.2}}, 2, 1, "Ranged")
        speed = {"weapon": {"SismicBlade": sword, "FastBow": bow}, "item": {"FastBow": bow_item}}

        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / "res.pak"
            archive.write_bytes(pack_rows(speed))
            self.assertEqual(read_speed_rows(archive), speed)
            combined = combine_speed_and_range(self.game, read_speed_rows(archive))
            archive.write_bytes(pack_rows(combined))
            self.assertEqual(read_speed_rows(archive), combined)
            archive.write_bytes(archive.read_bytes()[:-1] + b"!")
            with self.assertRaisesRegex(ValueError, "payload"):
                read_speed_rows(archive)

        swing, = combined["weapon"]["SismicBlade"]["strikeChain"]
        self.assertEqual(swing["area"], {"width": 6, "height": 0, "shape": 0,
                                         "offsetCaseX": 0.6, "offsetCaseY": -1})
        self.assertEqual(swing["props"], {"range": 18, "speed": 0.4})
        self.assertEqual(swing["fxProps"], {"fxScale": [2.4, 1.5], "fxOffset": [10, -20], "fxStartFrame": 2})
        for field in ("charge", "animSpd", "hitFrame", "lockCtrlAfter", "fxId"):
            self.assertEqual(swing[field], sword["strikeChain"][0][field])
        self.assertEqual(combined["weapon"]["FastBow"], bow)
        self.assertEqual(combined["item"]["FastBow"], bow_item)
        self.assertIn("SnakeFang", combined["weapon"])
        self.assertEqual(sword["strikeChain"][0]["area"]["width"], 3)
        self.assertEqual(sword["strikeChain"][0]["fxProps"]["fxScale"], [1.2, 0.75])

    def test_swing_scaling_requires_a_hitbox_and_an_effect(self):
        strikes = self.game["weapon"]["lines"][0]["strikeChain"]
        strikes[0]["fxId"] = "swing"
        strikes[0]["fxProps"] = {"fxInnerColor": 123}
        strikes[2]["fxId"] = "specialMove"
        strikes.append({**strike(3, 0, 0), "fxId": "swing"})
        scaled = changes(self.game)["weapon"]["SismicBlade"]["strikeChain"]

        self.assertEqual(scaled[0]["fxProps"], {"fxInnerColor": 123, "fxScale": [2, 2]})
        self.assertNotIn("fxProps", scaled[1])
        self.assertEqual(scaled[2], strikes[2])
        self.assertEqual(scaled[3]["fxProps"], {"fxScale": [2, 2]})

    def test_whips_scale_by_variant_without_changing_projectile_rows(self):
        self.game["item"]["lines"].extend([
            {"id": "Whip", "group": 0, "props": {}},
            {"id": "LightningWhip", "group": 1, "props": {"range": 2, "count": 10}},
            {"id": "TentacleWhip", "group": 0, "props": {}},
        ])
        self.game["weapon"]["lines"].extend([
            {"item": "Whip", "strikeChain": [{**strike(6, 3, 1, y=-0.7, range=0.3), "fxId": "whip"}]},
            {"item": "LightningWhip", "strikeChain": [strike(6, 3, 1, range=6)]},
            {"item": "TentacleWhip", "strikeChain": [strike(0, 0, 1, range=10, speed=4)]},
        ])
        for multiplier in (2, 3):
            with self.subTest(multiplier=multiplier):
                rows = changes(self.game, multiplier)
                weapons = rows["weapon"]
                whip, = weapons["Whip"]["strikeChain"]
                electric, = weapons["LightningWhip"]["strikeChain"]
                tentacle, = weapons["TentacleWhip"]["strikeChain"]
                self.assertEqual(whip["area"]["width"], 6 * multiplier)
                self.assertEqual(whip["fxProps"]["fxScale"], [multiplier, multiplier])
                self.assertAlmostEqual(whip["props"]["range"], 0.3 * multiplier)
                self.assertEqual(electric["props"]["range"] + 3, 9 * multiplier)
                electric_props = rows["item"]["LightningWhip"]["props"]
                self.assertEqual(electric_props["range"] + 3, 5 * multiplier)
                self.assertEqual(electric_props["count"], 10)
                self.assertEqual(tentacle["props"], {"range": 10 * multiplier, "speed": 4})
                self.assertNotIn("FastBow", weapons)

        speed_row = with_index({"item": "Whip", "strikeChain": [
            {**strike(6, 3, 1, y=-0.7, range=0.3), "fxId": "whip",
             "charge": 0.1, "fxProps": {"fxOffset": [5, -2]}},
        ]}, len(self.game["weapon"]["lines"]) - 3)
        combined = combine_speed_and_range(self.game, {"weapon": {"Whip": speed_row}}, 3)
        whip, = combined["weapon"]["Whip"]["strikeChain"]
        self.assertEqual(whip["area"]["width"], 18)
        self.assertEqual(whip["fxProps"], {"fxOffset": [15, -6], "fxScale": [3, 3]})
        self.assertEqual(whip["charge"], 0.1)

    def test_read_stock_pak_and_reject_corrupt_checksum(self):
        payload = b'{"sheets": []}'
        slot = b"\x08data.cdb\x00" + struct.pack("<III", 0, len(payload), zlib.adler32(payload)) + b"DATA"
        pak = struct.pack("<4sII", b"PAK\x01", 12 + len(slot), len(payload)) + slot + payload
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / "res.pak"
            archive.write_bytes(pak)
            self.assertEqual(read_castledb(archive.parent), payload)
            archive.write_bytes(pak[:-1] + b"!")
            with self.assertRaisesRegex(ValueError, "checksum"):
                read_castledb(archive.parent)


if __name__ == "__main__":
    unittest.main()
