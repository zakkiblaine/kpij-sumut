import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
PAGE = (ROOT / "jembatan-6m.html").read_text(encoding="utf-8")
BRIDGE = (ROOT / "bridge.js").read_text(encoding="utf-8")

class BridgeSixMeterTabTests(unittest.TestCase):
    def test_new_tab_reuses_bridge_renderer_and_applies_six_meter_minimum(self):
        self.assertIn('data-min-bridge-length="6"', PAGE)
        self.assertRegex(PAGE, r'<script src="bridge\.js\?v=[^"]+"></script>')
        self.assertIn('src="bridge-filter.js?', PAGE)
        self.assertIn('document.body.dataset.minBridgeLength?window.BRIDGE_FILTERS.filterBridgesByMinimumLength(records,Number(document.body.dataset.minBridgeLength)):records', BRIDGE)
        self.assertIn('raw=bridgeRecords()', BRIDGE)

    def test_every_view_and_export_uses_same_filtered_bridge_population(self):
        self.assertIn("function bridgeRecords()", BRIDGE)
        self.assertIn("raw=bridgeRecords()", BRIDGE)
        self.assertIn("all=bridgeRecords()", BRIDGE)
        self.assertIn("bridgeRecords().find", BRIDGE)
        self.assertIn("bridgeRecords().filter", BRIDGE)

    def test_navigation_links_to_the_new_bridge_tab(self):
        self.assertIn('href="jembatan-6m.html">Jembatan &gt; 6 m</a>', PAGE)
        self.assertIn('href="jembatan-6m.html"', (ROOT / "jembatan.html").read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
