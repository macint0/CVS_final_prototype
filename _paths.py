"""Shared paths. Importing this puts the QuantiPhy repo on sys.path so `import qp` works."""
import os
import sys
from pathlib import Path

PROTOTYPE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = PROTOTYPE_DIR.parent
# Set QUANTIPHY_ROOT to use a QuantiPhy checkout somewhere other than next to this folder.
QUANTIPHY_ROOT = Path(os.environ.get("QUANTIPHY_ROOT") or PROJECT_ROOT / "QuantiPhy")
UPLOAD_DIR = PROTOTYPE_DIR / ".uploads"
# Bundled examples with saved detections, so Frame geometry runs without a GPU (see DEPLOY.md).
DEMO_DIR = PROTOTYPE_DIR / "demo"
DEMO_CACHE_DIR = DEMO_DIR / "cache"

if str(QUANTIPHY_ROOT) not in sys.path:
    sys.path.insert(0, str(QUANTIPHY_ROOT))
