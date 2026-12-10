"""Bundled demo examples and their saved detections, with no detector or GPU."""
import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

from prototype import demo_examples
from prototype.media import MediaInput
from prototype.models import build_model
from prototype.models.frame_geometry import detections
from prototype.models.geometry import NAME


class DemoExamplesTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def test_lists_only_examples_whose_media_exists(self):
        (self.root / "clips").mkdir()
        (self.root / "clips" / "boat.png").write_bytes(b"picture")
        listing = self.root / "examples.json"
        listing.write_text(json.dumps({"examples": [
            {"name": "present", "media": "clips/boat.png", "question": "What is the length of the boat in cm?"},
            {"name": "missing", "media": "clips/gone.mp4", "question": "What is the length of the boat in cm?"},
        ]}), encoding="utf-8")
        with patch.object(demo_examples, "DEMO_DIR", self.root), \
             patch.object(demo_examples, "EXAMPLES_FILE", listing):
            examples = demo_examples.load_examples()
        self.assertEqual([e["name"] for e in examples], ["present"])
        self.assertEqual(examples[0]["path"], (self.root / "clips" / "boat.png").resolve())

    def test_no_listing_means_no_examples(self):
        with patch.object(demo_examples, "EXAMPLES_FILE", self.root / "absent.json"):
            self.assertEqual(demo_examples.load_examples(), [])

    def test_saved_demo_detections_answer_without_cache_or_detector(self):
        media_path = self.root / "scene.png"
        media_path.write_bytes(b"synthetic media key")
        bundled = self.root / "bundled"
        bundled.mkdir()
        queries = ["boat", "ruler"]
        boxes = np.array([[[[10, 10, 50, 20]], [[130, 80, 160, 90]]]], np.float32)
        artifact = detections.pack_detections(
            {"queries": queries, "width": 200, "height": 120},
            {"boxes": boxes, "scores": np.full(boxes.shape[:-1], 0.9), "frame_idx": np.arange(1)})
        detections.cache_path(media_path, queries, bundled).write_bytes(artifact)
        with patch.dict(os.environ, {"FRAME_GEOMETRY_CACHE": "", "FRAME_GEOMETRY_URL": ""}), \
             patch.object(detections, "DEMO_CACHE_DIR", bundled):
            result = build_model(NAME).answer(MediaInput("image", media_path), "length of ruler = 3 m",
                                              "What is the length of the boat in cm?")
        self.assertAlmostEqual(result.value, 400)
        self.assertEqual(result.extra["Detection source"], "saved demo detections")

    def test_missing_detections_point_to_the_demo_examples(self):
        media_path = self.root / "scene.png"
        media_path.write_bytes(b"other media")
        with patch.dict(os.environ, {"FRAME_GEOMETRY_CACHE": "", "FRAME_GEOMETRY_URL": ""}), \
             patch.object(detections, "DEMO_CACHE_DIR", self.root):
            with self.assertRaisesRegex(ValueError, "Demo examples"):
                detections.load_detections(MediaInput("image", media_path), ["boat"])


if __name__ == "__main__":
    unittest.main()
