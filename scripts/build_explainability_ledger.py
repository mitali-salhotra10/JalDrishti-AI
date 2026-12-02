"""Runner script to generate the per-catchment mathematical proof & explainability ledger."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from jaldrishti.explainability_engine import build_proof_ledger

if __name__ == "__main__":
    build_proof_ledger(project_root=ROOT)
