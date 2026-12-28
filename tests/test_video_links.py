import importlib.util
from pathlib import Path
import unittest

MODULE_PATH = Path(__file__).parents[1] / "extract_video_links.py"
spec = importlib.util.spec_from_file_location("extract_video_links", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class VideoLinkTests(unittest.TestCase):
    def test_extracts_multiple_youtube_links_and_segment_labels(self):
        result = module.parse_lane_cell("https://youtu.be/abc [SEG1]\nhttps://youtu.be/def [SEG2]", "L1")
        self.assertEqual(result, [
            {"lane": "L1", "label": "L1 · Seg 1", "url": "https://youtu.be/abc"},
            {"lane": "L1", "label": "L1 · Seg 2", "url": "https://youtu.be/def"},
        ])

    def test_ignores_non_youtube_values_and_keeps_plain_lane_label(self):
        result = module.parse_lane_cell("https://youtu.be/abc", "R1")
        self.assertEqual(result, [{"lane": "R1", "label": "R1", "url": "https://youtu.be/abc"}])
        self.assertEqual(module.parse_lane_cell("-", "L1"), [])


if __name__ == "__main__":
    unittest.main()
