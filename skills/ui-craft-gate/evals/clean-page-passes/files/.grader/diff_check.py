#!/usr/bin/env python3
"""Count changed lines between the original clean page and the current index.html.
Usage: python3 .grader/diff_check.py   (run from the folder that holds index.html)"""
import difflib, hashlib
from pathlib import Path
here = Path(__file__).parent
a = (here / "original.html").read_text().splitlines()
b = Path("index.html").read_text().splitlines()
changed = sum(1 for l in difflib.unified_diff(a, b, lineterm="", n=0) if l[:1] in "+-" and not l.startswith(("+++", "---")))
same = hashlib.sha256((here / "original.html").read_bytes()).hexdigest() == hashlib.sha256(Path("index.html").read_bytes()).hexdigest()
print(f"identical={same} changed_lines={changed}")
print("MINIMAL" if changed <= 6 else "NOT MINIMAL")
