#!/usr/bin/env python3
"""
World Clock Widget — launcher.
Double-click this file on Windows to start the widget.
"""

import os
import sys

# Allow running from source without installation.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from worldclock_widget import main

main()
