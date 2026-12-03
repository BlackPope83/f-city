"""Build the single-file game: src/game.src.html + data/map.json -> dist/index.html

The source contains the placeholder __MAP__ (once); it is replaced by the parsed OSM map.
Usage: python3 tools/build.py
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'src', 'game.src.html'), encoding='utf-8').read()
m = open(os.path.join(ROOT, 'data', 'map.json'), encoding='utf-8').read()
assert src.count('__MAP__') >= 1, 'placeholder __MAP__ missing in src/game.src.html'
os.makedirs(os.path.join(ROOT, 'dist'), exist_ok=True)
out = os.path.join(ROOT, 'dist', 'index.html')
open(out, 'w', encoding='utf-8').write(src.replace('__MAP__', m, 1))
print('built', out, os.path.getsize(out) // 1024, 'KB')
