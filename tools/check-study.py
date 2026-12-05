"""Check the same navigation contract for all 60 learning pages."""
from pathlib import Path
import json,re
from html.parser import HTMLParser
root=Path(__file__).resolve().parents[1]/"site"
class Scan(HTMLParser):
    def __init__(self):
        super().__init__();self.anchors=[];self.toggles=[];self.progress=[];self.ids=[]
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if t=="a":self.anchors.append(a)
        if "data-study-toggle" in a:self.toggles.append(a["data-study-toggle"])
        if "data-study-progress" in a:self.progress.append(a["data-study-progress"])
        if "id" in a:self.ids.append(a["id"])
def scan(name):
    s=(root/name).read_text(encoding="utf-8");obj=Scan();obj.feed(s);return s,obj
def plan(s):return json.loads(re.search(r'<script type="application/json" id="study-plan">(.*?)</script>',s,re.S)[1])
home,h=scan("index.html")
steps=plan(home);assert len(steps)==60 and len({x["objective"] for x in steps})==30
assert h.progress==["0"]
assert any(a.get("data-study-resume")=="true" for a in h.anchors)
for index,x in enumerate(steps):
    assert x["phase"]==("learn" if index%2==0 else "apply")
    s,p=scan(x["url"])
    assert plan(s)==steps
    assert 'class="study-lesson-page"' in s
    assert s.count('class="study-pair-tabs"')==1
    assert s.count('class="study-dock"')==1
    assert s.count('class="study-finish"')==1
    assert p.toggles==[x["key"]]
    actions=[a for a in p.anchors if a.get("data-study-complete")==x["key"]]
    assert len(actions)==1 and actions[0]["href"]==(steps[index+1]["url"] if index+1<60 else "practice.html"),x
    assert not re.search(r'<nav class="pager"',s),x
    expected={t["url"] for t in steps if t["objective"]==x["objective"]}
    assert expected<=set(a.get("href") for a in p.anchors if "data-study-step" in a),x
    assert any(a.get("href")==f'domain-{x["domain"]}.html#objective-{x["objective"].replace(".","-")}' for a in p.anchors)
    assert s.count('data-qid=')==(1 if x["phase"]=="apply" else 0)
for d in range(1,6):
    s,p=scan(f"domain-{d}.html")
    assert p.progress==[str(d)]
    for x in [t for t in steps if t["domain"]==d]:
        assert "objective-"+x["objective"].replace(".","-") in p.ids
        assert any(a.get("data-study-step")==x["key"] and a.get("href")==x["url"] for a in p.anchors)
for n in range(1,7):
    s,p=scan(f"exam-{n}.html")
    assert 'class="study-dock"' not in s and 'id="exam-data"' in s
assert json.loads((root/"edition.json").read_text())["navigation_revision"]==4
print("Study navigation: 60 steps, 30 paired objectives, 5 domain maps, 6 distraction-free exam routes verified.")
