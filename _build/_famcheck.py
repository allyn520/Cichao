import json, re, collections
cards = json.load(open('_build/data.json', encoding='utf-8'))['cards']
SUF = ['ational','ation','ition','tion','sion','ment','ness','ity','ance','ence','able','ible','ive','ous','ful','less','ally','ing','ed','es','s','er','or','ist','al','ic','ly','ize','ise','ify','en']
def stem(w):
    w = w.lower()
    if ' ' in w: return w
    changed = True
    while changed and len(w) > 5:
        changed = False
        for s in sorted(SUF, key=len, reverse=True):
            if w.endswith(s) and len(w) - len(s) >= 4:
                w = w[:-len(s)]; changed = True; break
    if w.endswith('e') and len(w) > 5: w = w[:-1]
    return w
g = collections.defaultdict(list)
for c in cards:
    if c.get('type') != 'word': continue
    g[stem(c['w'])].append(c['w'])
fams = {k:v for k,v in g.items() if len(v) > 1}
print('families', len(fams), 'of', len(g))
for k,v in list(fams.items())[:30]: print(k, v)
print('---big---')
for k,v in sorted(fams.items(), key=lambda x:-len(x[1]))[:10]: print(k, len(v), v[:8])
