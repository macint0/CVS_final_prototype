"""Save OWLv2 detections for every bundled demo example, so Frame geometry answers them without a GPU.

Run once on the GPU machine (environment from requirements-geometry-worker.txt), from anywhere:

    python build_demo_cache.py

It reads demo/examples.json, runs the detector locally for each example's media and the object
queries its prior/question produce, writes the result to demo/cache/, and prints each answer next to
the ground truth. Commit demo/ afterwards. Existing saved detections are reused, not recomputed.
"""
import argparse
import math
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
if "prototype" not in sys.modules:  # same bootstrap as app.py: works whatever the folder is called
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "prototype", HERE / "__init__.py", submodule_search_locations=[str(HERE)])
    package = importlib.util.module_from_spec(spec)
    sys.modules["prototype"] = package
    spec.loader.exec_module(package)

from prototype._paths import DEMO_CACHE_DIR  # noqa: E402
from prototype.demo_examples import EXAMPLES_FILE, load_examples  # noqa: E402
from prototype.media import MediaInput, kind_from_path, probe_fps  # noqa: E402
from prototype.models import build_model  # noqa: E402
from prototype.models.frame_geometry import detections  # noqa: E402

_detector = None


def detect_locally(path, kind, queries, _endpoint):
    """Stand-in for the HTTP worker call: same detector, same packed artifact."""
    global _detector
    from prototype.models.frame_geometry.detect import OwlDetector, load_video_dets, run_video

    if _detector is None:
        print("  loading OWLv2 (first time only)...")
        _detector = OwlDetector()
    with TemporaryDirectory(prefix="demo-cache-") as directory:
        output = Path(directory) / "detections.npz"
        if not run_video(_detector, str(path), queries, output)["ok"]:
            raise ValueError(f"No frames could be decoded from {path.name}.")
        meta, found = load_video_dets(output)
    return detections.pack_detections(meta, found)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--only", help="build just the example with this name")
    args = parser.parse_args()

    examples = [e for e in load_examples() if not args.only or e.get("name") == args.only]
    if not examples:
        sys.exit(f"No examples with existing media found in {EXAMPLES_FILE}.")
    DEMO_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    os.environ["FRAME_GEOMETRY_CACHE"] = str(DEMO_CACHE_DIR)
    os.environ["FRAME_GEOMETRY_URL"] = "local"  # routed to detect_locally below
    detections.request_detections = detect_locally

    model = build_model("Frame geometry")
    failures = 0
    for example in examples:
        print(f"\n{example.get('name') or example['media']}")
        kind = kind_from_path(example["path"])
        fps = None if kind == "image" else float(example.get("fps") or probe_fps(example["path"]) or 30.0)
        try:
            answer = model.answer(MediaInput(kind, example["path"], fps), example.get("prior", ""),
                                  example["question"], example.get("depth_info", ""),
                                  automatic_reference=bool(example.get("automatic_reference")))
        except Exception as exc:
            failures += 1
            print(f"  FAILED: {type(exc).__name__}: {exc}")
            continue
        evidence = answer.evidence or {}
        print(f"  detections: {evidence.get('detection_source', 'none needed')}")
        if evidence.get("used_fallback"):
            failures += 1
            print(f"  NO MEASUREMENT ({evidence.get('reason')}). Reword the prior/question or pick another clip.")
            continue
        truth = example.get("ground_truth")
        line = f"  answer: {answer.value:.4g} {answer.unit or ''}"
        if truth is not None and answer.ok and not math.isclose(truth, 0):
            line += f"   (ground truth {truth:g} {example.get('ground_truth_unit') or ''})"
        print(line)
    print(f"\nSaved detections are in {DEMO_CACHE_DIR}. Commit the demo/ folder to publish them.")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
