from __future__ import annotations

import os
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DEMO_DIR = ROOT / "demo"
if str(DEMO_DIR) not in sys.path:
    sys.path.insert(0, str(DEMO_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "demo_project.settings")

try:
    import django

    django.setup()
except ImportError:
    pass
