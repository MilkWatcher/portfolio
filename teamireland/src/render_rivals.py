#!/usr/bin/env python3
"""Usage: python3 render_rivals.py rivals.json strategy.json out_rivals.html  (template: rivals_template.html next to this script)"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
def blob(p): return json.dumps(json.load(open(p, encoding='utf-8')), ensure_ascii=False).replace('</', '<\\/')
tpl = open(os.path.join(here, 'rivals_template.html'), encoding='utf-8').read()
for k in ('__RIVALS__', '__STRATEGY__'): assert tpl.count(k) == 1, k
out = tpl.replace('__RIVALS__', blob(sys.argv[1])).replace('__STRATEGY__', blob(sys.argv[2]))
open(sys.argv[3], 'w', encoding='utf-8').write(out)
print('wrote', sys.argv[3], len(out), 'bytes')
