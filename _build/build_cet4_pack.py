# -*- coding: utf-8 -*-
"""用 ECDICT（MIT 协议）构建「CET-4 大纲词」可安装词库包。

用法：
    python _build/build_cet4_pack.py [ecdict.csv 路径]
不传路径时依次找：_build/ecdict.csv、%TEMP%/ecdict-src/ecdict.csv。
输出：_build/cet4_pack.json（由 build_html.py 内嵌进 词巢.html）

规则：
- 只取 tag 里含 cet4 的词条；去掉带点缩写、非字母词；
- 与 data.json 里已有的 741 条高频词表按单词去重（重复的留给高频词表，不出现两张同名卡）；
- 释义、音标、词形来自 ECDICT；不含例句（ECDICT 没有中文例句）。
"""
import csv, io, json, os, re, sys, tempfile

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)


def find_csv():
    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        return sys.argv[1]
    cands = [os.path.join(BASE, 'ecdict.csv'),
             os.path.join(tempfile.gettempdir(), 'ecdict-src', 'ecdict.csv')]
    for p in cands:
        if os.path.isfile(p):
            return p
    raise SystemExit('找不到 ecdict.csv，请传入路径；下载：https://github.com/skywind3000/ECDICT')


POS_MAP = {
    'n': 'n.', 'v': 'v.', 'vt': 'vt.', 'vi': 'vi.', 'a': 'adj.', 'adj': 'adj.',
    'ad': 'adv.', 'adv': 'adv.', 'prep': 'prep.', 'conj': 'conj.', 'pron': 'pron.',
    'int': 'int.', 'num': 'num.', 'art': 'art.', 'aux': 'aux.', 'abbr': 'abbr.',
}
EXCHANGE_KEYS = ['p', 'd', 'i', '3', 'r', 't', 's']   # 展开时由应用映射成中文标签
CJK_RE = re.compile(r'[\u4e00-\u9fff]')


def norm_ipa(s):
    s = (s or '').strip().strip('/[]')
    s = s.replace('ә', 'ə').replace('Ә', 'ə')
    s = s.replace("'", 'ˈ').replace(',', 'ˌ').replace(':', 'ː')
    s = s.replace('ɡ', 'g')
    return re.sub(r'\s+', ' ', s).strip()


def split_lines(trans):
    """ECDICT 的 translation 用字面量 \\n 或真换行分隔多义项。"""
    t = (trans or '').replace('\\n', '\n')
    return [x.strip() for x in t.split('\n') if x.strip()]


def clean_line(line):
    """返回 (带词性的整行, 词性标签, 去掉词性的释义正文)；没有中文的行返回空串。"""
    raw = line.strip()
    raw = re.sub(r'^\[[^\]]{1,6}\]\s*', '', raw)        # 去掉 [经] [医] 之类的领域前缀
    if not raw or not CJK_RE.search(raw):
        return '', '', ''
    m = re.match(r'^([A-Za-z]{1,5})\.\s*(.*)$', raw)
    if m:
        p = m.group(1).lower()
        rest = m.group(2)
        pos = POS_MAP.get(p, p + '.')
    else:
        pos, rest = '', raw
    rest = rest.replace(',', '，')
    rest = re.sub(r'，\s*', '，', rest).strip('，;； ')
    rest = re.sub(r'；+', '；', rest).replace('...', '…').replace('。。。', '…')
    if not rest:
        return '', '', ''
    return ((pos + ' ' + rest).strip(), pos, rest)


def build_cn(lines):
    """cn：第一条义项的正文（词性单独放 pos 字段，避免「vt.vt.」重复）；
    第二条若词性不同且总长不超过 64 字则并入；其余没并进 cn 的义项放 defs（带词性的整行），
    这样详情页的「词典释义补充」只显示 cn 里没有的内容，不再整段重复。"""
    cleaned = []
    for ln in lines:
        full, pos, body = clean_line(ln)
        if full:
            cleaned.append((full, pos, body))
    if not cleaned:
        return '', '', []
    first_full, first_pos, first_body = cleaned[0]
    cn = first_body
    merged_second = False
    if len(cleaned) > 1:
        second_full, second_pos, second_body = cleaned[1]
        if second_pos != first_pos and len(first_body) + len(second_body) + 1 <= 64:
            cn = first_body + '；' + second_full
            merged_second = True
    rest = cleaned[2:] if merged_second else cleaned[1:]
    extras = []
    for full, _, _ in rest[:3]:
        if len(full) > 180:
            full = full[:178] + '…'
        extras.append(full)
    if len(cn) > 90:
        cn = cn[:88] + '…'
    return cn, first_pos, extras


def parse_forms(exchange):
    out = []
    parts = {}
    for part in (exchange or '').split('/'):
        if ':' in part:
            k, v = part.split(':', 1)
            parts[k.strip()] = v.strip()
    for k in EXCHANGE_KEYS:
        v = parts.get(k, '')
        if not v:
            continue
        v = v.split(',')[0].strip()
        if v:
            out.append(k + '=' + v)
    return ';'.join(out[:5])


def slug(word):
    return re.sub(r'[^a-z0-9]', '', word.lower())


def main():
    src = find_csv()
    data = json.load(io.open(os.path.join(BASE, 'data.json'), encoding='utf-8'))
    used = set()
    for c in data['cards']:
        for v in str(c.get('w', '')).split('/'):
            if v.strip():
                used.add(v.strip().lower())

    csv.field_size_limit(10 ** 9)
    rows = []
    ids = set()
    skipped_dup = 0
    skipped_bad = 0
    with io.open(src, encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            tag = (row.get('tag') or '').split()
            if 'cet4' not in tag:
                continue
            w = (row.get('word') or '').strip()
            if not re.fullmatch(r"[A-Za-z][A-Za-z'\-]*", w):
                skipped_bad += 1
                continue
            lw = w.lower()
            if lw in used:
                skipped_dup += 1
                continue
            cn, pos, defs = build_cn(split_lines(row.get('translation')))
            if not cn:
                skipped_bad += 1
                continue
            cid = 'c4_' + slug(w)
            if cid in ids:
                skipped_bad += 1
                continue
            ids.add(cid)
            ipa = norm_ipa(row.get('phonetic'))
            defs_extra = '\n'.join(defs)
            rows.append([lw, ipa, pos, cn, defs_extra, parse_forms(row.get('exchange'))])
            used.add(lw)

    rows.sort(key=lambda r: r[0])
    pack = {
        'meta': {
            'id': 'cet4-full',
            'name': '四级大纲词',
            'packName': 'CET-4 大纲词库包',
            'short': 'C4',
            'color': '#3f6f8e',
            'desc': '四级大纲词表（ECDICT），已排除高频词表里已有的词',
            'count': len(rows),
            'source': 'ECDICT · MIT License · skywind3000/ECDICT',
            'built': '2026-12-16',
        },
        'cols': ['w', 'ipa', 'pos', 'cn', 'defs(extra)', 'forms'],
        'rows': rows,
    }
    out = os.path.join(BASE, 'cet4_pack.json')
    io.open(out, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(pack, ensure_ascii=False, separators=(',', ':')))
    print('pack written:', out, os.path.getsize(out), 'bytes')
    print('rows:', len(rows), 'dup-skipped:', skipped_dup, 'bad-skipped:', skipped_bad)
    for r in rows[:4] + rows[1500:1503]:
        print(r)


if __name__ == '__main__':
    main()