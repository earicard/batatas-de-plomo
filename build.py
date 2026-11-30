#!/usr/bin/env python3
"""Concatenate src/*.js (in name order) into a single self-contained dist/index.html."""
import glob, os
root = os.path.dirname(os.path.abspath(__file__))
js = '\n'.join(open(f, encoding='utf-8').read() for f in sorted(glob.glob(os.path.join(root, 'src', '*.js'))))
shell = open(os.path.join(root, 'shell.html'), encoding='utf-8').read()
os.makedirs(os.path.join(root, 'dist'), exist_ok=True)
out = os.path.join(root, 'dist', 'index.html')
open(out, 'w', encoding='utf-8').write(shell.replace('/*__BUNDLE__*/', js))
print(out, os.path.getsize(out), 'bytes')
