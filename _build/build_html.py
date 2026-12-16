# -*- coding: utf-8 -*-
"""把 tpl_head + tpl_views + data.json + cet4_pack.json + tpl_tail 拼成单文件应用。
用法：python _build/build_html.py
输出：项目根目录下的 词巢.html
"""
import json, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
OUT = os.path.join(ROOT, '词巢.html')

def dump(obj):
    # "</" 会让 <script> 提前结束，统一转义
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

data = json.load(open(os.path.join(BASE, 'data.json'), encoding='utf-8'))
data_json = dump(data)

pack_path = os.path.join(BASE, 'cet4_pack.json')
if os.path.isfile(pack_path):
    pack = json.load(open(pack_path, encoding='utf-8'))
else:
    pack = {}
pack_json = dump(pack)

def read(name):
    return open(os.path.join(BASE, name), encoding='utf-8').read()

head, views, tail = read('tpl_head.html'), read('tpl_views.html'), read('tpl_tail.html')
assert tail.count('__DATA__') == 1, 'tpl_tail.html 里必须恰好有一个 __DATA__ 占位符'
assert tail.count('__PACK__') == 1, 'tpl_tail.html 里必须恰好有一个 __PACK__ 占位符'
tail = tail.replace('__DATA__', data_json).replace('__PACK__', pack_json)
full = head + views + tail

assert '<script>' in full and full.rstrip().endswith('</html>'), '模板拼接结果不完整'
open(OUT, 'w', encoding='utf-8', newline='\n').write(full)
print('written:', OUT)
print('size KB:', os.path.getsize(OUT) // 1024)
print('pack rows:', len(pack.get('rows', [])))