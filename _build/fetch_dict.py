# -*- coding: utf-8 -*-
"""从 PDF 解析结果生成词条，并批量抓取有道词典数据（音标/释义/变形/双语例句）。"""
import json, os, re, sys, time, html, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = os.path.dirname(os.path.abspath(__file__))
PARSED = r"D:\zzzdoubao\_words_parsed.json"
CACHE = os.path.join(BASE, "dict_cache.json")

SECTION_INFO = {
    "二": ("core-verb", "核心动词"),
    "三": ("core-noun", "核心名词"),
    "四": ("core-adj", "核心形容词"),
    "五": ("core-adv", "高频副词"),
    "六": ("listening", "听力场景词"),
    "七": ("writing", "写作翻译表达"),
    "八": ("phrase", "高频短语"),
}


def clean_word(s):
    return s.replace("★", "").replace("\u200b", "").strip()


def query_of(w):
    # 取斜杠前的第一个表达，去掉括号补充说明
    w = re.split(r"\s*/\s*", w)[0]
    w = re.sub(r"\s*\([^)]*\)", "", w)
    return w.strip()


def load_parsed():
    d = json.load(open(PARSED, encoding="utf-8"))
    entries = []
    for sec in ["二", "三", "四", "五", "六"]:
        for e in d.get(sec, []):
            w = clean_word(e["word"])
            if w == "单词" or not w:
                continue
            entries.append({
                "id": "w%d" % (len(entries) + 1),
                "type": "word",
                "w": w,
                "q": query_of(w),
                "pos": e.get("pos", ""),
                "cn": e.get("cn", ""),
                "coll": re.sub(r"\s+", " ", e.get("coll", "")).strip(),
                "scene": e.get("scene", ""),
                "star": "★" in e["word"],
                "sec": sec,
                "deck": SECTION_INFO[sec][0],
                "deckName": SECTION_INFO[sec][1],
            })
    # 词条去重：同词合并，保留第一次出现，丰富释义/搭配
    by_word = {}
    merged = []
    for e in entries:
        key = e["w"].lower()
        if key not in by_word:
            by_word[key] = e
            merged.append(e)
        else:
            old = by_word[key]
            if len(e["cn"]) > len(old["cn"]):
                old["cn"] = e["cn"]
            if e["coll"] and e["coll"] not in old["coll"]:
                old["coll"] = (old["coll"] + "；" + e["coll"]).strip("；")
            old["star"] = old["star"] or e["star"]
            if e["scene"] and e["scene"] not in old["scene"]:
                old["scene"] = (old["scene"] + "、" + e["scene"]).strip("、")
            if not old["pos"] and e["pos"]:
                old["pos"] = e["pos"]
    for i, e in enumerate(merged):
        e["id"] = "w%d" % (i + 1)
    entries = merged

    phrases = []
    for sec in ["七", "八"]:
        for e in d.get(sec, []):
            w = clean_word(e["word"])
            if w in ("英文表达", "短语") or not w:
                continue
            phrases.append({
                "id": "p%d" % (len(phrases) + 1),
                "type": "phrase",
                "w": w,
                "q": query_of(w),
                "pos": "",
                "cn": re.sub(r"\s+", " ", e.get("cn", "")).strip(),
                "coll": re.sub(r"\s+", " ", e.get("coll", "")).strip(),
                "theme": e.get("theme", ""),
                "scene": e.get("theme", ""),
                "star": False,
                "sec": sec,
                "deck": SECTION_INFO[sec][0],
                "deckName": SECTION_INFO[sec][1],
            })
    return entries, phrases


def strip_tags(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    return html.unescape(s).strip()


def tr_text(item):
    if isinstance(item, str):
        return item
    if isinstance(item, list):
        return "；".join(tr_text(x) for x in item if tr_text(x))
    if isinstance(item, dict):
        return item.get("#text", "") or tr_text(item.get("i", ""))
    return ""


def fetch_one(q):
    url = "https://dict.youdao.com/jsonapi?q=" + urllib.parse.quote(q)
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json",
    })
    for attempt in range(3):
        try:
            raw = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "ignore")
            data = json.loads(raw)
            break
        except Exception:
            if attempt == 2:
                return q, {"ok": False}
            time.sleep(1 + attempt)
    else:
        return q, {"ok": False}

    out = {"ok": True, "uk": "", "us": "", "defs": [], "forms": {}, "ex": [], "src": "youdao"}

    ec = (data.get("ec") or {}).get("word") or []
    if ec:
        w0 = ec[0]
        out["uk"] = (w0.get("ukphone") or "").strip()
        out["us"] = (w0.get("usphone") or "").strip()
        for tr in w0.get("trs") or []:
            for t in tr.get("tr") or []:
                l = t.get("l") or {}
                val = tr_text(l.get("i"))
                val = re.sub(r"\s+", " ", val).strip()
                if val:
                    out["defs"].append(val)
        for wf in w0.get("wfs") or []:
            f = wf.get("wf") or {}
            if f.get("name") and f.get("value"):
                out["forms"][f["name"]] = f["value"]

    pairs = (data.get("blng_sents_part") or {}).get("sentence-pair") or []
    for p in pairs[:6]:
        en = strip_tags(p.get("sentence", ""))
        zh = strip_tags(p.get("sentence-translation", ""))
        if en and zh:
            out["ex"].append({"en": en, "zh": zh})
    out["defs"] = out["defs"][:4]
    out["ex"] = out["ex"][:3]
    return q, out


def main():
    words, phrases = load_parsed()
    print("words:", len(words), "phrases:", len(phrases))

    all_entries = words + phrases
    queries = sorted({e["q"] for e in all_entries if e["q"]})

    cache = {}
    if os.path.exists(CACHE):
        try:
            cache = json.load(open(CACHE, encoding="utf-8"))
        except Exception:
            cache = {}

    todo = [q for q in queries if q not in cache or not cache[q].get("ok")]
    print("queries:", len(queries), "todo:", len(todo))

    done = 0
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {pool.submit(fetch_one, q): q for q in todo}
        for fut in as_completed(futures):
            q, res = fut.result()
            cache[q] = res
            done += 1
            if done % 25 == 0 or done == len(todo):
                print(f"{done}/{len(todo)}  {time.time()-t0:.0f}s  {q}", flush=True)
                json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    ok = sum(1 for v in cache.values() if v.get("ok"))
    print("cache total:", len(cache), "ok:", ok)
    json.dump({"words": words, "phrases": phrases}, open(os.path.join(BASE, "entries.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
