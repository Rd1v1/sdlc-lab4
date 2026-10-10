"""Compatibility wrapper for common LAB4/5 tests with a JUnit report."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.test import main
raise SystemExit(main(['--lab', 'web', '--junit', 'artifacts/web-junit.xml', *sys.argv[1:]]))
