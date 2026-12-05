"""Release checks: original and imported content, navigation, question data and offline manifest."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,re
root=Path(__file__).resolve().parents[1]/"site"
class Parse(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[];self.ids=[];self.questions=[];self.glossary=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "id" in a:self.ids.append(a["id"])
        if "data-qid" in a:self.questions.append(a["data-qid"])
        if "glossary-entry" in a.get("class","").split():self.glossary+=1
        for k in ("href","src"):
            if k in a:self.links.append(a[k])
pages={}
for f in sorted(root.glob("*.html")):
    p=Parse();p.feed(f.read_text(encoding="utf-8"));pages[f.name]=p
edition=json.loads((root/"edition.json").read_text(encoding="utf-8"))
errors=[];questions=[];link_count=0
for f,p in pages.items():
    if len(set(p.ids))!=len(p.ids):errors.append(f+" duplicate id: "+str([x for x in set(p.ids) if p.ids.count(x)>1]))
    questions.extend(p.questions)
    for href in p.links:
        u=urlsplit(href)
        if u.scheme or u.netloc:continue
        link_count+=1
        path=unquote(u.path) or f
        if not (root/path).exists():errors.append(f+" missing "+path)
        if u.fragment and path in pages and unquote(u.fragment) not in pages[path].ids:errors.append(f+" missing anchor "+href)
assert len(questions)==len(set(questions))==42,(len(questions),len(set(questions)))
assert len(pages)==edition["pages"]==105,(len(pages),edition)
assert pages["glossary.html"].glossary==edition["glossary"]>=300
assert sum("deep-dive" in p.ids for p in pages.values())==30
assert len([x for x in pages if re.fullmatch(r"(saqif|utkarsh)-[1-7]\.html",x)])==14
assert all(x in pages for x in ["library.html","labs.html","exams.html","reading-workshop.html"])
assert (root/"assets/UTKARSH-LICENSE.txt").read_text().startswith("MIT License")
ids=set();stems=set();multi=0
for n in range(1,7):
    text=(root/f"exam-{n}.html").read_text(encoding="utf-8")
    data=json.loads(re.search(r'<script id="exam-data" type="application/json">(.*?)</script>',text,re.S)[1])
    assert data["set"]==n and data["timed"]==(n in (2,3))
    assert len(data["questions"])==60
    assert len({q["scenario"] for q in data["questions"]})==(4 if n in (2,3) else 6)
    for i,q in enumerate(data["questions"],1):
        assert q["number"]==i and q["id"] not in ids and q["stem"] not in stems
        assert len(q["options"])==4 and all(q["options"]) and q["rationale"] and q["stem"]
        assert len(q["answer"]) in (1,2) and set(q["answer"])<=set("ABCD")
        assert q["domains"] and set(q["domains"])<=set(["D1","D2","D3","D4","D5"])
        ids.add(q["id"]);stems.add(q["stem"]);multi+=len(q["answer"])==2
assert len(ids)==360 and multi>0
sw=(root/"sw.js").read_text()
offline=json.loads(re.search(r"const FILES=(\[.*?\]);",sw)[1])
assert all("./"+f in offline for f in pages)
for path in offline:assert (root/unquote(urlsplit(path).path)).exists(),path
index=json.loads((root/"assets/search-index.js").read_text().removeprefix("window.ARCHREAD_INDEX=").strip().removesuffix(";"))
assert {x["url"] for x in index}==set(pages)
for x in index:
    if re.fullmatch(r"exam-\d\.html",x["url"]):assert len(x["text"])<150
assert not errors,errors[:30]
print(json.dumps({**edition,"local_links_checked":link_count,"multi_response_community_items":multi,"offline_assets":len(offline),"broken_links":len(errors)},ensure_ascii=False))
