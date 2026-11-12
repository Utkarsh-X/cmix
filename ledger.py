"""
Top-level shim for ChronoCompress CLI (python ledger.py <cmd>).
"""

import sys
from pathlib import Path

# Add experiments directory to sys.path
EXPERIMENTS_DIR = Path(__file__).resolve().parent / "experiments"
if str(EXPERIMENTS_DIR) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS_DIR))

from ledger.cli import main

if __name__ == "__main__":
    sys.exit(main())
