"""Colour names shown for each Palette input. Run: python3 tests/test_colornames.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import p2pp.colornames as colornames

assert colornames.color2rgb("#FF8000") == {"r": 255, "g": 128, "b": 0}, colornames.color2rgb("#FF8000")
assert colornames.find_nearest_colour("FF8000") == "DarkOrange", colornames.find_nearest_colour("FF8000")
assert colornames.find_nearest_colour("FFFFFF") == "White"
print("ok")
