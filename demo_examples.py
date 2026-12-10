"""Bundled demo examples: media, prompts and saved detections that run without a GPU.

demo/examples.json lists the examples; media files live under demo/ and their detections under
demo/cache/ (written by build_demo_cache.py on a GPU machine). See DEPLOY.md.
"""
import json

from ._paths import DEMO_DIR

EXAMPLES_FILE = DEMO_DIR / "examples.json"


def load_examples():
    """Examples whose media file exists, each with its absolute `path` added."""
    if not EXAMPLES_FILE.is_file():
        return []
    data = json.loads(EXAMPLES_FILE.read_text(encoding="utf-8"))
    examples = []
    for item in data.get("examples", []):
        path = (DEMO_DIR / item["media"]).resolve()
        if path.is_file() and item.get("question"):
            examples.append(dict(item, path=path))
    return examples
