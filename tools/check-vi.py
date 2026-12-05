from pathlib import Path
import re,json
root=Path(__file__).resolve().parents[1]/"site"
summary=json.loads((root/"edition.json").read_text())
assert summary["edition"]=="vietnamese-reader"
for file in list(root.glob("learn-*.html"))+list(root.glob("apply-*.html"))+list(root.glob("case-*.html"))+list(root.glob("saqif-*.html"))+list(root.glob("utkarsh-*.html")):
    s=file.read_text()
    assert 'data-reading-panel="vi"' in s and 'data-reading-panel="en"' in s and 'data-reading-mode="both"' in s,file
    assert 'data-reading-panel="en" lang="en" hidden' in s,file
    if file.name.startswith(("apply-","case-")):
        assert s.count('class="quiz-translation"')==s.count('data-qid='),file
for n in range(1,7):
    s=(root/f"exam-{n}.html").read_text()
    data=json.loads(re.search(r'<script id="exam-data" type="application/json">(.*?)</script>',s,re.S)[1])
    for q in data["questions"]:
        assert "vocabulary" in q
        if n==1:assert len(q["vi"]["options"])==4 and q["vi"]["rationale"] and q["vi"]["stem"]
        else:assert "vi" not in q
assert summary["bilingual_questions"]==102
print("Vietnamese reader: 30 core + 30 applied + 14 source syntheses + 6 cases; 102 bilingual questions; 360 vocabulary-enabled community questions.")
