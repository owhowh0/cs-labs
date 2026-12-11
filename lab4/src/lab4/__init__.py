import sys
from pathlib import Path

# Add lab4 directory to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from des_task import main  # noqa: E402

__all__ = ["main"]
