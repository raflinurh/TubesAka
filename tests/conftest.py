"""Konfigurasi pytest: tambahkan root project ke sys.path agar paket `src` bisa diimpor."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
