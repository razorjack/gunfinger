import json
import unittest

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
