#!/usr/bin/env python3
"""Regenerate the setup page: inject the region table into index.tmpl.html -> index.html.
Usage: tools/gen-setup.py   (reads REGIONS from the current index.html if no table is given)"""
import re, pathlib, sys
d = pathlib.Path(__file__).resolve().parent.parent / 'overlay/airootfs/usr/share/luminos/setup'
cur = (d / 'index.html').read_text()
m = re.search(r'const REGIONS=(\[.*?\]);\n', cur, re.S)
if not m: sys.exit('no REGIONS table in index.html')
(d / 'index.html').write_text((d / 'index.tmpl.html').read_text().replace('__REGIONS__', m.group(1)))
print('wrote', d / 'index.html', 'regions:', m.group(1).count('], [') + 1)
