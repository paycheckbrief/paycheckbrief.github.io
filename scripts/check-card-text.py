#!/usr/bin/env python3
"""Fail if any card description still ends mid-word."""
import subprocess
import sys

sys.exit(subprocess.call([sys.executable, 'scripts/fix-card-text.py']))
