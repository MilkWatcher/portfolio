#!/usr/bin/env python3
"""Usage: python3 render.py data.json out.html  (template: index.html next to this script)"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(sys.argv[1], encoding='utf-8'))
blob = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
tpl = open(os.path.join(here, 'index_template.html'), encoding='utf-8').read()
assert tpl.count('__DATA__') == 1
open(sys.argv[2], 'w', encoding='utf-8').write(tpl.replace('__DATA__', blob))
print('wrote', sys.argv[2], len(blob), 'bytes of data')
