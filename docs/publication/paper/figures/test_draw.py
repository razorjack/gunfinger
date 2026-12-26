import json
import unittest

import cues
import draw


class PhaseBins(unittest.TestCase):
    def test_extra_fields(self):
        data = json.loads(draw.PUBLIC.read_text())
        self.assertEqual(len(draw.public_bins(data)), 20)
        for obj in (data, data["bins"][0], data["bins"][0]["found"]):
            obj["inventory"] = ["example"]
            with self.assertRaises(ValueError):
                draw.public_bins(data)
            del obj["inventory"]


class CuePlacement(unittest.TestCase):
    def test_markdown_figure(self):
        data = json.loads((cues.HERE / "cue-placement.json").read_text())
        self.assertEqual((cues.HERE / "cue-placement.svg").read_text(), cues.draw(data))
