# -*- coding: utf-8 -*-
"""把 PDF 词条 + 有道词典数据合并成应用内嵌数据。"""
import json, os, re, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
entries = json.load(open(os.path.join(BASE, "entries.json"), encoding="utf-8"))
cache = json.load(open(os.path.join(BASE, "dict_cache.json"), encoding="utf-8"))

CJK = r"\u4e00-\u9fff"


def tidy(s):
    s = (s or "").replace("\u200b", "").replace("\xa0", " ")
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"(?<=[" + CJK + r"])\s+(?=[" + CJK + r"])", "", s)
    s = re.sub(r"(?<=[" + CJK + r"])\s+(?=[，。；：、！？（）“”])", "", s)
    s = re.sub(r"(?<=[，。；：、！？（）“”])\s+(?=[" + CJK + r"])", "", s)
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    s = s.replace("( ", "(").replace(" )", ")")
    return s.strip()


FORM_ORDER = ["第三人称单数", "现在分词", "过去式", "过去分词", "复数", "比较级", "最高级"]

# 少数短语在词典里没有合适例句，补一条贴近四级话题的例句
PHRASE_EX = {
    "protect cultural heritage": ("We should take effective measures to protect cultural heritage.", "我们应该采取有效措施保护文化遗产。"),
    "pay a New Year visit": ("During the Spring Festival, people pay a New Year visit to their relatives and friends.", "春节期间，人们会走亲访友、互相拜年。"),
    "be diligent and thrifty": ("Being diligent and thrifty is a traditional virtue of the Chinese nation.", "勤俭节约是中华民族的传统美德。"),
    "teach students according to their aptitude": ("Good teachers teach students according to their aptitude.", "好老师懂得因材施教。"),
    "reduce students' burden": ("The policy is expected to reduce students' burden.", "这项政策有望减轻学生负担。"),
    "sit for long hours": ("Sitting for long hours is harmful to your health.", "久坐对身体健康有害。"),
    "start one's own business": ("More and more graduates choose to start their own business.", "越来越多的毕业生选择自主创业。"),
    "rural revitalization": ("Rural revitalization is a key strategy for China's development.", "乡村振兴是中国发展的重要战略。"),
    "neighborhood relations": ("Good neighborhood relations make the community more harmonious.", "良好的邻里关系让社区更加和谐。"),
    "honest business practice": ("Honest business practice is essential for a company's long-term success.", "诚信经营对企业的长远发展至关重要。"),
}


def shorten(s, limit=90):
    s = tidy(s)
    if len(s) <= limit:
        return s
    cut = s[:limit]
    m = max(cut.rfind("；"), cut.rfind("。"), cut.rfind("，"), cut.rfind(";"))
    if m > 30:
        cut = cut[:m]
    return cut.rstrip("；，;") + "…"



def filter_forms(forms, pos):
    """按词性过滤有道返回的词形，避免名词卡片展示动词变化。"""
    pos = (pos or "").lower()
    keys = []
    is_v = "v" in pos or not pos
    is_n = "n" in pos or not pos
    is_adj = "adj" in pos or "a" in pos or not pos
    if is_v:
        keys += ["第三人称单数", "现在分词", "过去式", "过去分词"]
    if is_n:
        keys += ["复数"]
    if is_adj:
        keys += ["比较级", "最高级"]
    out = []
    for k in FORM_ORDER:
        if k in keys and forms.get(k):
            out.append([k, tidy(forms[k])])
    return out


def pick_examples(exs, word, limit=2):
    """优先选包含目标词、长度适中的例句。"""
    variants = [v.strip().lower() for v in re.split(r"\s*/\s*", word) if v.strip()]
    def score(e):
        en = e["en"].lower()
        hit = any(re.search(r"\b" + re.escape(v) + r"\b", en) for v in variants)
        length_ok = 25 <= len(e["en"]) <= 150
        return (0 if hit else 1, 0 if length_ok else 1, abs(len(e["en"]) - 70))
    pool = sorted(exs, key=score)
    out = []
    for e in pool:
        en, zh = tidy(e["en"]), tidy(e["zh"])
        if not en or not zh:
            continue
        if any(en == x["en"] for x in out):
            continue
        out.append({"en": en, "zh": zh})
        if len(out) >= limit:
            break
    return out


cards = []

for e in entries["words"]:
    d = cache.get(e["q"], {})
    pos = tidy(e["pos"])
    cn = tidy(e["cn"])
    forms = [] if "/" in e["w"] else filter_forms(d.get("forms", {}), pos)
    ex = pick_examples(d.get("ex", []), e["w"], 2)
    cards.append({
        "id": e["id"],
        "type": "word",
        "w": tidy(e["w"]),
        "ipa": tidy(d.get("uk", "")),
        "ipaUs": tidy(d.get("us", "")),
        "pos": pos,
        "cn": cn,
        "defs": [shorten(x) for x in d.get("defs", [])[:2]],
        "forms": forms,
        "ex": ex,
        "note": tidy(e.get("coll", "")),
        "star": bool(e.get("star")),
        "scene": tidy(e.get("scene", "")),
        "deck": e["deck"],
        "deckName": e["deckName"],
        "theme": "",
    })

for e in entries["phrases"]:
    d = cache.get(e["q"], {})
    ex = pick_examples(d.get("ex", []), e["w"], 2)
    if not ex and e["w"] in PHRASE_EX:
        en, zh = PHRASE_EX[e["w"]]
        ex = [{"en": en, "zh": zh}]
    cards.append({
        "id": e["id"],
        "type": "phrase",
        "w": tidy(e["w"]),
        "ipa": tidy(d.get("uk", "")),
        "ipaUs": tidy(d.get("us", "")),
        "pos": "phr.",
        "cn": tidy(e["cn"]),
        "defs": [shorten(x) for x in d.get("defs", [])[:1]],
        "forms": [],
        "ex": ex,
        "note": tidy(e.get("coll", "")),
        "star": False,
        "scene": tidy(e.get("theme", "")),
        "deck": e["deck"],
        "deckName": e["deckName"],
        "theme": tidy(e.get("theme", "")),
    })

# 去掉空例句，统计
with open(os.path.join(BASE, "data.json"), "w", encoding="utf-8") as f:
    json.dump({"meta": {
        "title": "CET-4 高频词 600 · 15 天冲刺",
        "source": "用户 PDF 词表 + 有道词典释义/例句",
        "built": datetime.date.today().isoformat(),
        "wordCount": sum(1 for c in cards if c["type"] == "word"),
        "phraseCount": sum(1 for c in cards if c["type"] == "phrase"),
    }, "cards": cards}, f, ensure_ascii=False, separators=(",", ":"))

print("cards:", len(cards), "words:", sum(1 for c in cards if c["type"] == "word"),
      "phrases:", sum(1 for c in cards if c["type"] == "phrase"))
print("size KB:", os.path.getsize(os.path.join(BASE, "data.json")) // 1024)
print("no example:", [c["w"] for c in cards if not c["ex"]][:20], "count", sum(1 for c in cards if not c["ex"]))
print("no forms words:", sum(1 for c in cards if c["type"] == "word" and not c["forms"]))
print(json.dumps(cards[0], ensure_ascii=False, indent=1))
