# -*- coding: utf-8 -*-
"""把内置 741 条（516 词 + 127 表达 + 98 短语）的内容字段换为 ECDICT（MIT）+ 项目自编例句。

保留不动：id / type / w / deck / deckName / star / scene / theme / note / 顺序
被替换：ipa / ipaUs / pos / cn / defs / forms / ex
   - ipa/ipaUs/pos/cn/defs/forms 来自 ECDICT（build_cet4_pack.py 同款清洗）；
   - ECDICT 未收录的 90 条短语 + 2 条斜杠词：中文释义沿用自有词表的短译（无版权问题），
     音标留空，defs=[cn]；w434 / w493 取 ECDICT 的 barely / apartment 行；
   - ex 全部来自 _build/own_ex_0*.json（自编 1 句英文 + 中文翻译），不再含任何第三方抓取内容。

用法：
    python _build/build_builtin_ecdict.py [ecdict.csv 路径]
会直接改写 _build/data.json（先备份在 _build/backup/v20_data.json）。
"""
import csv, glob, io, json, os, re, sys, tempfile, collections

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
sys.path.insert(0, BASE)
from build_cet4_pack import find_csv, norm_ipa, split_lines, clean_line, build_cn, parse_forms  # noqa: E402

FORM_LABELS = {'p': '过去式', 'd': '过去分词', 'i': '现在分词', '3': '第三人称单数',
               'r': '比较级', 't': '最高级', 's': '复数'}

# ECDICT 里有 4 个词 phonetic 为空，补项目自写的通用音标（不是第三方抓取）
OWN_IPA = {'workplace': 'ˈwɜːkpleɪs', 'utilities': 'juːˈtɪlətiz',
           'roommate': 'ˈruːmmeɪt', 'check-in': 'ˈtʃek ɪn'}


def norm_ipa2(s):
    """ECDICT 里还有 є（旧式 /eə/ 记法）等字符，一并归一。"""
    s = norm_ipa(s)
    return s.replace('є', 'e')


def forms_from_exchange(exchange):
    out = []
    raw = parse_forms(exchange)
    for pair in raw.split(';'):
        if '=' not in pair:
            continue
        k, v = pair.split('=', 1)
        label = FORM_LABELS.get(k.strip())
        if label and v.strip():
            out.append([label, v.strip()])
    return out


# A1（v2.2）：同形异义 / WordNet 首义与中文主词性不一致的手写英文释义（宁缺勿错，不用机器猜）
MANUAL_EN = {
    'acquire': 'gain or obtain something through effort or experience',
    'apply': 'put into practical use; make a formal request',
    'concentrate': 'a concentrated substance; to focus attention or bring together',
    'contain': 'have or hold within; include',
    'convince': 'cause someone to believe firmly that something is true',
    'demonstrate': 'show or prove clearly; give a practical exhibition',
    'discuss': 'talk about a subject with others; examine in detail',
    'engage': 'take part in; occupy or attract someone\'s attention; hire',
    'ensure': 'make certain that something happens or is the case',
    'exchange': 'the act of giving one thing and receiving another in return; trade',
    'extend': 'make longer or larger; stretch out in space or time',
    'inspire': 'fill someone with the desire or confidence to do something; give rise to a feeling or idea',
    'involve': 'include as a necessary part; cause to participate',
    'maintain': 'keep in good condition or at the same level; continue to have or assert',
    'occur': 'happen or take place; come to mind',
    'realize': 'become aware of; achieve or make real',
    'reflect': 'throw back light or images; show or express; think deeply',
    'respond': 'give an answer or reaction to something',
    'reveal': 'make something known or visible that was hidden',
    'transform': 'change the form, appearance, or nature of something',
    'agenda': 'a list of items to be discussed at a meeting',
    'background': 'the circumstances or situation surrounding something; a person\'s experience and history',
    'competition': 'the act of competing; a contest for superiority',
    'conclusion': 'a judgment reached after reasoning; the end or close of something',
    'curious': 'eager to learn or know about something; strange or unusual',
    'discipline': 'training that enforces order; a field of study',
    'effect': 'a change or result produced by an action; an impression',
    'element': 'a part or component of something; a basic chemical substance',
    'exception': 'a person or thing not included in a general rule or statement',
    'function': 'the purpose or role of something; a mathematical relation',
    'performance': 'the way in which someone or something performs; a public presentation or show',
    'solution': 'an answer to a problem; a liquid mixture in which a substance is dissolved',
    'strategy': 'a plan of action designed to achieve a long-term goal',
    'stress': 'pressure or tension; special emphasis; a feeling of worry',
    'value': 'worth, importance, or usefulness; a numerical amount',
    'active': 'engaged in action or activity; currently functioning or in effect',
    'anxious': 'worried or nervous about something; eager',
    'current': 'happening or existing now; a flow of water, air, or electricity',
    'domestic': 'relating to the home or family; relating to one\'s own country',
    'external': 'relating to the outside; coming from outside',
    'moral': 'concerned with right and wrong; a lesson about right behavior',
    'primary': 'most important or main; first in order or development',
    'promotion': 'the act of moving to a higher position or rank; activities that advertise something',
    'reservation': 'an arrangement to keep a room, seat, or table; a doubt or qualification',
    'task': 'a piece of work to be done or undertaken',
    'raise': 'increase in amount, level, or salary; to lift or increase',
    'recommend': 'suggest that someone or something is suitable for a purpose',
    'amount': 'a quantity of something; the total sum',
    'prescription': 'a doctor\'s written order for medicine; the act of prescribing',
    'reject': 'a person or thing that is rejected; to refuse to accept or acknowledge',
    'frequent': 'happening or occurring often',
    'affect': 'have an effect on; influence',
}

POS_GROUP = {'n': 'n', 'v': 'v', 'a': 'adj', 'adj': 'adj', 's': 'adj', 'r': 'adv', 'adv': 'adv', 'ad': 'adv'}


def wanted_pos_group(pos):
    p = (pos or '').strip().lower()
    if p == 'n.':
        return 'n'
    if p in ('v.', 'vt.', 'vi.'):
        return 'v'
    if p in ('adj.', 'a.'):
        return 'adj'
    if p in ('adv.', 'ad.'):
        return 'adv'
    return ''


def parse_definition_lines(defn):
    """把 ECDICT 的 WordNet 释义按行拆成 (词性组, 正文)；兼容 v. / v / a. / s 等前缀。"""
    lines = [x.strip() for x in (defn or '').replace('\\n', '\n').split('\n') if x.strip()]
    out = []
    for ln in lines:
        m = re.match(r'^(n|v|adj|a|adv|r|s|ad|prep|conj|pron)\.?\s+(.+)$', ln)
        if m:
            out.append((POS_GROUP.get(m.group(1).lower(), m.group(1).lower()), m.group(2).strip()))
        else:
            out.append(('', ln))
    return out


def en_def(defn, pos='', word=''):
    """A1（v2.2）：不保留 EN: 前缀和孤立词性字母；优先选与中文主词性一致的释义，黑板词用手写。"""
    key = (word or '').strip().lower()
    if key in MANUAL_EN:
        return MANUAL_EN[key]
    parsed = parse_definition_lines(defn)
    if not parsed:
        return ''
    want = wanted_pos_group(pos)
    cand = [text for g, text in parsed if want and g == want]
    txt = cand[0] if cand else parsed[0][1]
    txt = re.sub(r'^[Ee][Nn]:\s*', '', txt).strip()
    txt = re.sub(r'^[anvrs]\s+', '', txt).strip()
    if len(txt) > 150:
        txt = txt[:148] + '…'
    return txt


def extra_defs(cn, pos, extras):
    """A1：多义项只留一条与 cn 第一义项词性一致的中文补充；没有同词性的就回退 [cn]（详情页自动去重，不显示错词性义项）。"""
    if not extras:
        return []
    if len(extras) > 1:
        want = (pos or '').strip().lower()
        for d in extras:
            m = re.match(r'^([A-Za-z]{1,5}\.)\s+', d)
            if m and m.group(1).lower() == want:
                return [d]
        return [cn]
    return [extras[0]]


def main():
    src = find_csv()
    csv.field_size_limit(10 ** 9)
    index = {}
    with io.open(src, encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            k = (row.get('word') or '').strip().lower()
            if k and k not in index:
                index[k] = row

    data = json.load(io.open(os.path.join(BASE, 'data.json'), encoding='utf-8'))
    cards = data['cards']

    ex_map = {}
    for fp in sorted(glob.glob(os.path.join(BASE, 'own_ex_0*.json'))):
        for k, v in json.load(io.open(fp, encoding='utf-8')).items():
            ex_map[k] = v

    stat = collections.Counter()
    missing = []
    for c in cards:
        cid = c['id']
        w_raw = c['w'].strip()
        w = w_raw.lower()
        row = index.get(w)
        if row is None and w in ('barely / hardly',):
            row = index.get('barely'); stat['special'] += 1
        if row is None and w in ('flat / apartment',):
            row = index.get('apartment'); stat['special'] += 1
        if row is None:
            base = re.sub(r'\s*\([^)]*\)', '', w).strip()
            row = index.get(base)
        if row is not None:
            raw_lines = split_lines(row.get('translation'))
            # 去掉 [电] [法] [医] 这类专业领域义项，避免「获得，学到；目标锁定」这种串味
            kept = [ln for ln in raw_lines if not re.match(r'^\s*\[[^\]]{1,6}\]', ln)]
            cn, pos, extras = build_cn(kept or raw_lines)
            if not cn:
                # 极少数 ECDICT 行没有中文，退回英文释义
                cn = en_def(row.get('definition'), pos, w_raw) or w_raw
                pos = pos or ''
                extras = []
                stat['fallback_cn'] += 1
            ipa = norm_ipa2(row.get('phonetic')) or OWN_IPA.get(w, '')
            defs = extra_defs(cn, pos, extras)
            if not defs:
                ed = en_def(row.get('definition'), pos, w_raw)
                defs = [ed] if ed else [((pos + ' ' + cn).strip())]
            forms = forms_from_exchange(row.get('exchange')) if c.get('type') == 'word' else []
            if c.get('type') == 'phrase' and not pos:
                pos = 'phr.'
            if cid == 'w434':
                defs = ['adv. 勉强地；几乎不（= hardly）']
            c['ipa'] = ipa
            c['ipaUs'] = ipa
            c['pos'] = pos
            c['cn'] = cn
            c['defs'] = defs
            c['forms'] = forms
            stat['ecdict'] += 1
        else:
            # ECDICT 未收录的写作表达：短译沿用自有词表，音标留空，defs=[cn]
            cn = (c.get('cn') or '').strip()
            pos = 'phr.'
            c['ipa'] = ''
            c['ipaUs'] = ''
            c['pos'] = pos
            c['defs'] = [cn]
            c['forms'] = []
            missing.append((cid, w_raw, cn))
            stat['own_phrase'] += 1

        v = ex_map.get(cid)
        if not v or '|' not in v:
            raise SystemExit('缺少自编例句: ' + cid + ' ' + w_raw)
        en, zh = v.split('|', 1)
        c['ex'] = [{'en': en.strip(), 'zh': zh.strip()}]

    data['meta']['source'] = '用户词表 + ECDICT（MIT）音标/释义/词形 + 项目自编例句与搭配'
    data['meta']['version'] = '2.1'
    data['meta']['revision'] = '2026-12-16'
    data['meta']['exampleSource'] = '项目自编（own_ex_01..08.json）'

    out = os.path.join(BASE, 'data.json')
    io.open(out, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(data, ensure_ascii=False, separators=(',', ':')))

    print('builtin rebuilt:', out, os.path.getsize(out), 'bytes')
    print(dict(stat))
    print('decks:', dict(collections.Counter(c['deck'] for c in cards)))
    print('types:', dict(collections.Counter(c['type'] for c in cards)))
    print('missing-from-ecdict:', len(missing))
    # 自检
    bad = [c['id'] for c in cards if not c.get('cn') or not c.get('defs') or not c.get('ex')]
    print('empty-field cards:', bad[:10], len(bad))
    chars = set()
    for c in cards:
        chars.update(ch for ch in c.get('ipa', '') if ord(ch) > 127)
    print('ipa non-ascii chars:', ' '.join(sorted(chars)))
    for cid in ('w1', 'w2', 'w434', 'w493', 'p1', 'p129', 'p192'):
        c = next(x for x in cards if x['id'] == cid)
        print(cid, json.dumps({k: c.get(k) for k in ('ipa', 'pos', 'cn', 'defs', 'forms', 'ex')}, ensure_ascii=False)[:360])


if __name__ == '__main__':
    main()