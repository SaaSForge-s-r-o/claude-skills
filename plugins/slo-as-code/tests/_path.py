"""Puts the plugin's checks/ directory on sys.path for the tests."""

import os
import sys

CHECKS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "checks")
if CHECKS not in sys.path:
    sys.path.insert(0, CHECKS)
