#!/usr/bin/env python3
"""Setup script to initialize SPOT project structure."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from utils.paths import ensure_directories


def main() -> None:
    """Initialize project directories."""
    print("🔧 SPOT Project Setup")
    print("=" * 50)

    print("\n📁 Creating directory structure...")
    ensure_directories("config.yaml")

    print("\n✅ Setup complete!")
    print("\nNext steps:")
    print("   1. Install dependencies: pip install -e .")
    print("   2. Run Phase 1: python scripts/01_download_data.py")
    print("   3. Download wind data manually (see data/raw/wind/README.md)")
    print("   4. Run Phase 2: python scripts/02_preprocess_data.py")


if __name__ == "__main__":
    main()
