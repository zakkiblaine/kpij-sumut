import unittest
from pathlib import Path

from extract_road_geometry import extract_features


SHP = Path(r"D:\Hermes ai\shp smd\SHP_RUAS_BALAI_MEDAN\RUAS_BALAI_2_2025.shp")


class RoadGeometryTests(unittest.TestCase):
    def test_extracts_unique_sumut_route_lines_with_valid_coordinates(self):
        features = extract_features(SHP)
        self.assertEqual(len(features), 173)
        ids = [feature["id"] for feature in features]
        self.assertEqual(len(ids), len(set(ids)))
        for feature in features:
            self.assertTrue(feature["id"])
            self.assertGreaterEqual(len(feature["parts"]), 1)
            for part in feature["parts"]:
                self.assertGreaterEqual(len(part), 2)
                for lon, lat in part:
                    self.assertTrue(97.0 <= lon <= 101.0, (feature["id"], lon))
                    self.assertTrue(0.0 <= lat <= 5.0, (feature["id"], lat))


if __name__ == "__main__":
    unittest.main()
