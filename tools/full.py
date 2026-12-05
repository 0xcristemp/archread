"""Build the complete static edition from the original reader and pinned community sources."""
import collections
import hashlib
import html
import json
import posixpath
import re
import shutil
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from markdown_it import MarkdownIt
import build as b

S,C=b.S,b.C
V=C/'community'
e=html.escape
p=b.p
link=b.link
ext=b.ext
md=MarkdownIt("commonmark", {"html":False,"linkify":False}).enable("table")
UA="https://github.com/utkarsh1agarwal/claude-architect-exam-guide"
UA_REF="2849ab6ee49e9295ac460cbc8327bc3a890ab75a"
SAQ="https://github.com/saqif-i/ccar-f-study-guide"
CEVO=b.base
DN="https://github.com/dnacenta/claude-certified-architect"
AD="https://github.com/aderegil/claude-certified-architect"
domain_names=[d[0] for d in b.D]

def read(name):
    return (V/name).read_text(encoding="utf-8")

def replace(path,old,new):
    f=S/path
    s=f.read_text(encoding="utf-8")
    if old not in s:
        raise ValueError(f"Missing insertion anchor: {path}: {old[:80]}")
    f.write_text(s.replace(old,new,1),encoding="utf-8")

def row(n,href,title,desc):
    return f'<div class="chapter-row"><span class="index-num">{e(str(n))}</span><div><a class="chapter-title" href="{e(href,quote=True)}">{e(title)}</a><span class="sub-link">{e(desc)}</span></div></div>'

def origin(m):
    return f'https://github.com/{m["repo"]}/blob/{m["ref"]}/{m["path"]}'

catalog=json.loads(read("saqif-catalog.json"))+json.loads(read("utkarsh-catalog.json"))
catalog_by_path={(m["repo"],m["path"]):m for m in catalog}
assert len(catalog)==14
guides={
"saqif-1":("Start here before the five domains. Focus on the mental models and reasoning method, not the old exam logistics or any suggested raw-score conversion.","Đọc phần mental models trước. Các thông tin số tình huống và quy đổi điểm trong nguồn cũ không dùng làm chuẩn. Bản CCAR-F v1.1 có 60 câu, 120 phút, 4/6 nhóm tình huống; điểm 720/1000 là điểm chuẩn hóa, không phải phần trăm đúng.","mental.html"),
"saqif-2":("Read the lifecycle of a model turn and tool results, then compare workflow patterns. Treat code and model-specific tool names as examples to verify against current docs.","Tập nhận diện stop_reason, tool_use_id, vòng lặp và điều kiện dừng. Tool được model yêu cầu không có nghĩa đã chạy thành công.","domain-1.html"),
"saqif-3":("Read for decomposition, isolation and the handoff contract. Make a small dependency graph before deciding whether to parallelize.","Chú ý phân rã đủ phạm vi, truyền context có chủ đích và thứ tự phụ thuộc. Không tin rằng subagent tự thấy dữ kiện của coordinator.","domain-1.html"),
"saqif-4":("Separate persistent project conventions, scoped guidance, on-demand skills and actual permissions. Check version-specific syntax against current Claude Code documentation.","Phân biệt CLAUDE.md, path rules, skills và cơ chế quyền thực thi. Đừng coi hierarchy prompt là sandbox.","domain-3.html"),
"saqif-5":("Watch the difference between schema compliance and evidence-based correctness. Compare forced tool extraction with current native structured outputs.","Schema chỉ đảm bảo hình dạng. Nullable, evidence, semantic validation và retry có giới hạn mới giúp tránh bịa dữ liệu.","domain-4.html"),
"saqif-6":("Follow the interface from tool descriptions to structured failures and permission enforcement. Read MCP configuration in its scope.","Nhận diện tool/resource/prompt, lỗi thực thi và empty success, retryability, phạm vi quyền và .mcp.json.","domain-2.html"),
"saqif-7":("Track the facts that must survive compression, then study escalation, calibration and claim-level provenance.","Context dài cần state bền vững, escalation theo tiêu chí quan sát được, calibration theo dữ liệu và nguồn cho từng claim.","domain-5.html"),
"utkarsh-1":("Use the worked examples and contrasting failure modes to revisit the seven official architecture objectives. SDK calls are version-dependent.","Đọc ví dụ loop, coordinator, hook, enforcement, decomposition và session. Mỗi lựa chọn phải phù hợp ràng buộc; không học thuộc tên tool SDK.","domain-1.html"),
"utkarsh-2":("Look at descriptions, scoped capabilities, error contracts and MCP boundaries; distinguish a model decision from application authorization.","Mô tả tool, scope, isError, cơ chế MCP và công cụ tìm code. Chú ý quyền thực thi khác tool_choice.","domain-2.html"),
"utkarsh-3":("Compare instructions at different scopes and plan/execution workflows. Re-derive each CI pattern rather than memorizing flags.","Đọc hierarchy, skills, rules, plan mode và CI. Xác minh các flag theo phiên bản CLI.","domain-3.html"),
"utkarsh-4":("Study explicit review criteria, example diversity, structured output and retries. Confirm native structured-output options and current batch limits in official docs.","Tiêu chí rõ, phản ví dụ, nullable field, semantic validation, batch, independent review. Không mặc định forced tool use là cách duy nhất.","domain-4.html"),
"utkarsh-5":("Read the failure cases first: missing source, stale observation, uncertain identity, poor confidence calibration. Map each to the appropriate control.","Tìm lỗi context, identity, escalation, provenance và review theo rủi ro. Confidence không thay thế evidence.","domain-5.html"),
"utkarsh-6":("Use this for recall after the core lessons, not as a substitute for understanding or current documentation.","Ôn nhanh sau khi học. Hãy tự giải thích điều kiện khiến một quy tắc đúng thay vì học thuộc câu tuyệt đối.","review.html"),
"utkarsh-7":("Adapt the schedule to your actual study time. Reserve the two timed mock sets until after the reading phase.","Học theo thời gian bạn có; giữ hai đề 4-scenario chưa xem để đo khả năng thật. Mốc điểm thô chỉ là chẩn đoán.","exams.html"),
}
def slug(s):
    return re.sub(r"[^\w -]", "", s.lower(),flags=re.UNICODE).replace(" ","-").strip("-") or "section"

def render_doc(m,src):
    src=src.split("<!-- support-footer -->")[0]
    src=re.sub(r"^# .+\n","",src,count=1)
    # Preserve author self-check disclosure blocks with an exact safe subset.
    markers={}
    def mark(match):
        line=match.group(0).strip()
        if line=="<details>": val="<details>"
        elif line=="</details>": val="</details>"
        else:
            label=re.sub(r"<[^>]+>","",line)
            val="<summary>"+e(label)+"</summary>"
        key=f"ARCHREADSAFE{len(markers)}MARKER"
        markers[key]=val
        return "\n\n"+key+"\n\n"
    src=re.sub(r"(?m)^(?:<details>|</details>|<summary>(?:<b>)?[^<\n]*(?:</b>)?</summary>)\s*$",mark,src)
    tokens=md.parse(src)
    seen=collections.Counter()
    toc=[]
    for i,t in enumerate(tokens[:-1]):
        if t.type=="heading_open" and tokens[i+1].type=="inline":
            title=tokens[i+1].content
            base=slug(title)
            idx=seen[base];seen[base]+=1
            anchor=base+("-"+str(idx) if idx else "")
            t.attrSet("id",anchor)
            if t.tag in ("h2","h3"):
                toc.append((t.tag,anchor,title))
    anchors={a for _,a,_ in toc}
    for t in tokens:
        for ch in t.children or []:
            if ch.type=="image":
                # Don't fetch third-party images or tracking pixels.
                ch.type="text";ch.tag="";ch.children=None
                ch.content="[Illustration: "+(ch.content or "see the source")+". Original source linked above.]"
            elif ch.type=="link_open":
                href=ch.attrGet("href") or ""
                u=urlsplit(href)
                if not u.scheme and not u.netloc:
                    if not u.path and u.fragment in anchors:
                        continue
                    target=posixpath.normpath(posixpath.join(posixpath.dirname(m["path"]),u.path)) if u.path else m["path"]
                    local=catalog_by_path.get((m["repo"],target))
                    if local and not u.fragment:
                        href=local["id"]+".html"
                    else:
                        href=urljoin(origin(m),href)
                    ch.attrSet("href",href)
                if urlsplit(href).scheme in ("http","https"):
                    ch.attrSet("target","_blank");ch.attrSet("rel","noopener noreferrer")
    result=md.renderer.render(tokens,md.options,{})
    for key,val in markers.items():
        result=result.replace("<p>"+key+"</p>",val)
    # Hide the source answer passages in the reader while preserving their wording.
    if m["id"].startswith("utkarsh-"):
        result=re.sub(r"(<p><strong>Answer:.*?</p>)",r'<details class="source-answer"><summary>Reveal source answer</summary>\1</details>',result,flags=re.S)
    result=result.replace("<table>",'<div class="table-scroll" tabindex="0" role="region" aria-label="Scrollable table"><table>').replace("</table>","</table></div>")
    nav='<details class="chapter-toc"><summary>In this reading · '+str(len(toc))+' sections</summary><nav aria-label="Reading sections">'+"".join(f'<a class="{tag}" href="#{e(a,quote=True)}">{e(t)}</a>' for tag,a,t in toc)+'</nav></details>'
    return result,nav

# Make the collection feel like a book, not a list of external links.
lib=b.head("Part I / Community library","Read beyond the essentials.","Two licensed collections, integrated into the Archread reader. Five sources, one study path.","14 source readings")
lib+='<div class="intro">'+p("Đọc trực tiếp trong Archread, không phải mở GitHub. Dùng bài cốt lõi trước; chỉ đọc sâu khi cần. Nội dung nguồn giữ tiếng Anh, mỗi trang có chỉ dẫn đọc tiếng Việt, nguồn gốc và lưu ý phiên bản.","vi")+p("Community notes are not official exam material. The two timed mock sets are held apart from the guided readings. Read current official documentation when product behavior or exam logistics differ.")+'</div>'
lib+='<section class="homepart"><div class="label">01 / Original synthesis</div><h2>Thirty objectives, revisited.</h2><div class="chapter-list">'
for i,n in enumerate(domain_names,1):
    lib+=row(f"{i:02}",f"domain-{i}.html",n,"Core, applied and expanded technical notes · English + Vietnamese")
lib+='</div><p class="smallnote">Independent Archread explanations cover the topic map of '+ext(CEVO,"Cevo Australia")+' and further decision patterns discussed by '+ext(DN,"dnacenta")+'. Their original text and artwork are not republished; no clear reuse license was identified.</p></section>'
for author, ids, intro in [
    ("Saqif · The seven volumes",[m for m in catalog if m["id"].startswith("saqif-")],"Read the orientation first. The source predates the current exam logistics; the study principles remain useful."),
    ("Utkarsh Agarwal · The domain guides",[m for m in catalog if m["id"].startswith("utkarsh-")],"Detailed worked examples, anti-patterns and review notes. Study the guides separately from timed mocks.")]:
    lib+='<section class="homepart"><div class="label">Licensed reading collection</div><h2>'+e(author)+'</h2>'+p(intro)+'<div class="chapter-list">'
    for i,m in enumerate(ids,1):
        lib+=row(f"{i:02}",m["id"]+".html",m["title"],m["license"]+" · Full source reading with bilingual orientation")
    lib+='</div></section>'
lib+='<section class="homepart"><div class="label">From understanding to implementation</div><h2>Field labs.</h2>'+row("06","labs.html","Six hands-on architecture exercises","Independent labs with deterministic acceptance checks")+'<p class="smallnote">Inspired by the public exam scenario categories. '+ext(AD,"aderegil original guided labs")+' remain linked, not adapted or copied, under their CC BY-NC-ND 4.0 license.</p></section>'
lib+='<section class="homepart"><div class="label">Independent practice</div><h2>Test your judgement.</h2>'+row("360","exams.html","Six community practice sets","240 guided questions + 120 reserved timed mock questions")+'</section>'
b.page("library.html","Community library",lib,kind="reference")

for m in catalog:
    ident=m["id"]
    text=read(ident+".md")
    body,nav=render_doc(m,text)
    en,vi,core=guides[ident]
    lead=b.head("Community library / "+("Saqif" if ident.startswith("saqif") else "Utkarsh"),m["title"]+".","A source reading, presented in the Archread edition.",m["license"])
    lead+='<div class="intro"><p class="source-byline">'+e(m["author"])+' · '+ext(origin(m),"Pinned original")+' · '+ext("https://creativecommons.org/licenses/by/4.0/" if m["license"].startswith("CC") else UA+"/blob/"+UA_REF+"/LICENSE",m["license"])+'</p><p class="smallnote">Presentation adapted by Archread: layout, navigation, selected answer disclosure, reading orientation and source links. Original English content is preserved except the title wrapper, promotional footer and image rendering. Source citations and ownership remain with the authors. Not a line-by-line technical audit.</p><section class="decision"><div class="label">Before you read</div>'+p(en)+b.details("Vietnamese orientation · Cách đọc",p(vi,"vi"))+'<p>'+link(core,"Read the related Archread chapter →")+'</p></section></div>'
    lead+='<p class="smallnote">Version note: use the current official exam guide for exam format and scoring. Verify SDK/CLI syntax, model support, pricing and feature limits against official docs. Schema validity is not a factual guarantee; prompt instructions do not enforce authorization.</p>'+nav+'<div class="community-prose">'+body+'</div><footer class="references"><div class="label">Source & attribution</div>'+ext(origin(m),"Original source by "+m["author"])+ext("https://creativecommons.org/licenses/by/4.0/" if m["license"].startswith("CC") else UA+"/blob/"+UA_REF+"/LICENSE",m["license"])+'<p>'+link("library.html","Return to the community library →")+'</p></footer>'
    b.page(ident+".html",m["title"],lead,lessonid=ident,kind="community")

# Deeper original technical readings on every blueprint objective.
deep=b.load("deep-dive.txt",4)
assert len(deep)==30 and {x[0] for x in deep}==set(b.core)
for ident,en,vi,example in deep:
    d=int(ident[0]);saq={1:2,2:6,3:4,4:5,5:7}[d]
    if ident in ("1.2","1.3"):saq=3
    section='<section class="deep-dive" id="deep-dive"><div class="label">Field note / Expanded reading</div><h2>Inside the architecture.</h2>'+p(en)+'<div class="label">Illustrative pseudocode · not an SDK signature</div><pre class="technical-example"><code>'+e(example)+'</code></pre>'+b.details("Vietnamese explanation · Giải nghĩa",p(vi,"vi"))+'<p class="smallnote">Go deeper: '+link(f"saqif-{saq}.html","Saqif’s volume")+' · '+link(f"utkarsh-{d}.html","Utkarsh’s domain guide")+' · '+link("library.html","All community readings")+'</p></section>'
    file=b.url(ident)
    replace(file,'<footer class="references">',section+'<footer class="references">')
    # Index the new bilingual content rather than just the short original summary.
    entry=next(x for x in b.index if x["url"]==file)
    entry["text"]+=" "+en+" "+vi+" "+example

# Six original exercises, not a derivative of the ND-licensed labs.
labs=b.load("labs-full.txt",6)
assert len(labs)==6
body=b.head("Part II / Field labs","Make the decision real.","Six small exercises. Start with local fixtures and deterministic tests; an API key is optional.","6 original exercises")
body+='<div class="intro">'+p("Các bài này do Archread biên soạn độc lập, không chuyển thể mã lab của aderegil. Làm bằng Python, TypeScript hoặc ngôn ngữ bạn thích. Mục tiêu là kiểm chứng nguyên lý chứ không chạy nhiều token.","vi")+'</div>'
for n,title,description,flow,checks,vi in labs:
    nodes=flow.split(" -> ")
    diagram='<figure class="lab-flow"><div class="label">Architecture / '+e(n)+'</div>'+"".join(f'<div class="flow-node"><span>{i+1:02}</span>{e(x)}</div>' for i,x in enumerate(nodes))+'<figcaption>Ordered stages; parallelize only independent operations.</figcaption></figure>'
    body+='<section class="homepart" id="lab-'+n+'"><div class="label">Exercise '+n+'</div><h2>'+e(title)+'</h2>'+p(description)+diagram+b.details("Acceptance checks","<ul>"+''.join("<li>"+e(x)+"</li>" for x in checks.split("; "))+"</ul>")+b.details("Vietnamese explanation",p(vi,"vi"))+'<p class="smallnote">'+link("case-"+str(int(n))+".html","Review the related production system →")+'</p></section>'
body+='<footer class="references">'+ext(AD,"Original external labs by aderegil")+'<p class="smallnote">Their CC BY-NC-ND 4.0 material is linked only; these fixture exercises are independent.</p></footer>'
b.page("labs.html","Field labs",body,kind="reference")

# Expand glossary with deduplication and alphabetical ordering.
gf=S/'glossary.html'
g=gf.read_text(encoding="utf-8")
pat=r'<div class="glossary-entry"><div><b>(.*?)</b><span lang="vi">(.*?)</span></div><a href="([^"]+)" class="">([^<]+)</a></div>'
matches=list(re.finditer(pat,g))
assert len(matches)==185,len(matches)
entries={html.unescape(x[1]).casefold():(html.unescape(x[1]),html.unescape(x[2]),x[3],x[4]) for x in matches}
for term,vi,ident in b.load("glossary-full.txt",3):
    entries.setdefault(term.casefold(),(term,vi,"english.html" if ident=="english" else b.url(ident),"EN" if ident=="english" else ident))
assert len(entries)>=300,len(entries)
rows="".join(f'<div class="glossary-entry"><div><b>{e(term)}</b><span lang="vi">{e(vi)}</span></div>{link(href,label)}</div>' for term,vi,href,label in sorted(entries.values(),key=lambda a:a[0].casefold()))
g=g[:matches[0].start()]+rows+g[matches[-1].end():]
g=g.replace("185 entries",str(len(entries))+" entries")
gf.write_text(g,encoding="utf-8")
next(x for x in b.index if x["url"]=="glossary.html")["text"]=" ".join(term+" "+vi for term,vi,_,_ in entries.values())

# Parse the original MIT practice sets. Keep the original wording and answer key.
QMARK=re.compile(r"^\*\*(?:Q)?(\d+)\.(?:\s+\(Select TWO\))?\*\*\s*",re.M)
AMARK=re.compile(r"^\*\*(?:Q)?(\d+)\. Answer:\s*([A-D](?:\s*,\s*[A-D])*)\*\*\s*\*\((D[1-5](?:\s*[,/]\s*D[1-5])*)\)\*\s*[—–-]\s*",re.M)
OMARK=re.compile(r"^[-*]\s+([A-D])\)\s*",re.M)
SCEN=re.compile(r"^## Scenario \d+:\s*(.*)$",re.M)
def plain(s):
    return s.strip()
def parse_set(n):
    q=read(f"exam-{n}-questions.md")
    a=read(f"exam-{n}-answers.md")
    assert "original material" in q and "none of it is drawn from" in q
    marks=list(QMARK.finditer(q)); keys=list(AMARK.finditer(a))
    assert len(marks)==len(keys)==60,(n,len(marks),len(keys))
    questions=[]
    for i,(m,k) in enumerate(zip(marks,keys)):
        assert int(m[1])==int(k[1])==i+1,(n,i+1)
        chunk=q[m.end():marks[i+1].start() if i+1<len(marks) else len(q)]
        chunk=re.split(r"\n(?:---\s*\n|## Scenario|\*End of Exam|<!--)",chunk,maxsplit=1)[0].strip()
        opts=list(OMARK.finditer(chunk))
        assert [x[1] for x in opts]==list("ABCD"),(n,i+1)
        ans=sorted(x.strip() for x in k[2].split(","))
        assert len(ans)==(2 if "Select TWO" in m[0] else 1)
        rationale=a[k.end():keys[i+1].start() if i+1<len(keys) else len(a)]
        rationale=re.split(r"\n(?:## |---\s*\n|<!--)",rationale,maxsplit=1)[0].strip()
        scenario=list(SCEN.finditer(q[:m.start()]))[-1][1].strip()
        scenario=re.sub(r"\s*\(Items \d+-\d+\)$","",scenario)
        stem=plain(chunk[:opts[0].start()])
        options=[plain(chunk[o.end():opts[j+1].start() if j+1<len(opts) else len(chunk)]) for j,o in enumerate(opts)]
        assert stem and rationale and all(options)
        questions.append({"id":f"ua-{n}-{i+1}","number":i+1,"scenario":scenario,"stem":stem,"options":options,"answer":ans,"domains":re.findall(r"D[1-5]",k[3]),"rationale":rationale})
    assert len({x["scenario"] for x in questions})==(4 if n in (2,3) else 6)
    return questions

sets={n:parse_set(n) for n in range(1,7)}
assert len({q["stem"] for qs in sets.values() for q in qs})==360
# Exam data is embedded as inert JSON, not executable upstream markup.
def inert_json(value):
    return json.dumps(value,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")

names={1:"Foundations / All six scenarios",2:"Timed mock A / Four scenarios",3:"Timed mock B / Four scenarios",4:"Hard practice / Set 4",5:"Hard practice / Set 5",6:"Hard practice / Set 6"}
body=b.head("Part II / Practice library","Practice to decide.","Six sets of original community questions, with source explanations and domain-level review.","360 questions")
body+='<div class="intro">'+p("Bắt đầu với các bộ luyện tập 1, 4, 5, 6. Giữ đề A và B chưa xem cho hai buổi thi thử độc lập 120 phút. Đề luyện tập hiện giải thích sau mỗi câu; đề thi thử chỉ hiện đáp án sau khi nộp hoặc hết giờ.","vi")+p("Source: Utkarsh Agarwal and contributors, MIT. These are original practice items, not actual exam questions. Scores here are raw exact-match results; they are not equivalent to Anthropic’s scaled score. Community rationales are not independently certified.")+'</div>'
body+='<section class="homepart"><div class="label">Guided practice / 240 items</div><h2>Build your judgement.</h2><div class="chapter-list">'
for n in (1,4,5,6):
    body+=row(f"{n:02}",f"exam-{n}.html",names[n],"60 questions · immediate feedback · saved local progress")
body+='</div></section><section class="homepart"><div class="label">Timed simulation / 120 reserved items</div><h2>Two fresh sittings.</h2><div class="chapter-list">'
for n in (2,3):
    body+=row("A" if n==2 else "B",f"exam-{n}.html",names[n],"60 questions · 120 minutes · review after submission")
body+='</div><p class="smallnote">Both use four scenario groups; exact domain mix is that of the upstream practice set, not a guaranteed official distribution. Keep them closed until you are ready.</p></section><footer class="references">'+ext(UA,"Original question bank and author attribution")+'<a href="assets/UTKARSH-LICENSE.txt">MIT license and copyright notice</a></footer>'
b.page("exams.html","Practice library",body,kind="reference")

for n,qs in sets.items():
    timed=n in (2,3)
    lead=b.head("Practice / "+("Timed simulation" if timed else "Guided reading"),names[n]+".","Read the entire question before deciding.","60 questions · "+("120 minutes" if timed else "Study at your pace"))
    lead+='<p class="source-byline">Utkarsh Agarwal & contributors · MIT · '+ext(UA+"/blob/"+UA_REF+f"/mock-exam/exam-{n}-questions.md","Original questions")+' · '+ext(UA+"/blob/"+UA_REF+f"/mock-exam/exam-{n}-answers.md","Original answer key")+'</p>'
    lead+='<div id="exam-app" class="exam-app"><p class="smallnote">Loading the practice reader…</p></div><noscript><p>This question player requires JavaScript. The original questions and answers are linked above.</p></noscript>'
    lead+='<script id="exam-data" type="application/json">'+inert_json({"set":n,"timed":timed,"questions":qs,"domains":domain_names})+'</script><script src="assets/exam.js" defer></script><footer class="references"><p class="smallnote">Original question and rationale wording is retained, with a new player, local scoring, navigation and source links. Some source rationales may use older SDK or API terminology. All selections and timing stay on this device.</p><a href="assets/UTKARSH-LICENSE.txt">MIT copyright and license</a><p>'+link("exams.html","All practice sets →")+'</p></footer>'
    b.page(f"exam-{n}.html",names[n],lead,kind="exam")
    # Exclude question and answer text from global search, keeping mock sets fresh.
    next(x for x in b.index if x["url"]==f"exam-{n}.html")["text"]="Original community practice set. "+names[n]
shutil.copyfile(V/"UTKARSH-LICENSE.txt",S/"assets/UTKARSH-LICENSE.txt")

# Additional English question-reading workshop with bilingual explanations.
workshop=[
("Despite vs because","Despite the new system instructions, the agent still calls a prohibited tool.","The old mitigation failed. The question is not asking for more of the same.","Mặc dù đã thêm prompt, lỗi vẫn xảy ra. Tìm cơ chế khác giải quyết đúng nguyên nhân."),
("Unless vs until","The endpoint must reject the operation unless identity has been verified.","Unless introduces the exception to rejection; until establishes a prerequisite.","Unless = trừ khi. Chưa có xác minh thì vẫn chặn; khi có xác minh hợp lệ mới xem xét thực thi."),
("Least disruptive","Which change is least disruptive while reducing tool-selection errors?","Look for the narrowest change that addresses the demonstrated cause before replacing the architecture.","Ít xáo trộn nhất nhưng vẫn phải giảm nhầm tool. Ưu tiên sửa interface nếu đó là nguyên nhân."),
("Without compromising","Reduce response latency without compromising accuracy or policy enforcement.","All constraints must hold. Faster but unauthorized execution is wrong.","Giảm độ trễ nhưng không hy sinh độ chính xác hoặc policy. Không chỉ tối ưu một mục tiêu."),
("Most reliable vs most flexible","Which approach most reliably prevents an unverified refund?","Reliability of a hard boundary requires execution-side enforcement, not simply flexible prompting.","Đề hỏi độ tin cậy của ràng buộc bắt buộc, không hỏi độ linh hoạt. Chọn gate thực thi phù hợp."),
("Insufficient evidence","Two accounts match the supplied name; neither has a verified identifier.","A plausible guess is not evidence. Disambiguate or escalate as appropriate.","Có hai tài khoản khớp tên nhưng thiếu định danh. Không chọn theo tài khoản gần đây."),
("Select TWO","Which two changes directly address both failure modes?","Check each option independently against the stem, then verify the exact required count.","Đọc đủ hai lỗi, đánh giá từng lựa chọn và kiểm tra số đáp án cần chọn."),
("Counterfactual","If the source document actually omits the tax ID, would another retry fix extraction?","Change one fact: absent evidence calls for null, not a forced value.","Đổi một dữ kiện: nếu nguồn thật sự không có thì null hoặc review, retry không tạo evidence."),
]
body=b.head("Part I / Exam English","Read the constraint.","Eight patterns for interpreting long architecture questions.","English first · Vietnamese on demand")
for i,(title,stem,en,vi) in enumerate(workshop,1):
    body+='<section class="homepart"><div class="label">Reading pattern '+f"{i:02}"+'</div><h2>'+e(title)+'</h2>'+p(stem)+b.details("Reading anatomy",p(en)+p(vi,"vi"))+'</section>'
body+='<p>'+link("english.html","Return to Exam English →")+'</p>'
b.page("reading-workshop.html","Reading the constraint",body,kind="reference")

# Cross-link everything from the existing book without changing its visual identity.
replace("index.html","Edition 01 · Dec 2026","Full Edition · Dec 2026")
replace("index.html","5 domains · 6 case studies","5 domains · 360 community questions")
replace("index.html",'<div class="chapter-list"><div class="chapter-row"><span class="index-num">06</span>', '<div class="chapter-list">'+row("—","exams.html","Practice library & timed mocks","240 guided questions · two reserved 60-question mocks")+row("—","labs.html","Six field labs","Local exercises with acceptance checks")+'<div class="chapter-row"><span class="index-num">06</span>')
replace("index.html",'</div></section><section class="homepart"><div class="label">Part II / Practice',row("—","library.html","Community reading library","14 complete source readings · expanded notes for all domains")+'</div></section><section class="homepart"><div class="label">Part II / Practice')
replace("english.html",'<nav class="pager"', '<section class="homepart"><div class="label">Deepen your reading</div><h2>Read the constraint.</h2>'+row("08","reading-workshop.html","Question-reading workshop","Eight patterns with bilingual reading anatomy")+'</section><nav class="pager"')
practice=S/"practice.html"
s=practice.read_text(encoding="utf-8")
start=s.index('<section class="homepart"><div class="label">Further practice')
end=s.index('<footer class="bookfooter">',start)
s=s[:start]+'<section class="homepart"><div class="label">Further practice</div><h2>Practice to decide.</h2>'+row("360","exams.html","Six integrated practice sets","240 guided questions and two reserved timed mock exams")+row("06","labs.html","Field labs","Exercises and acceptance checks")+'</section>'+s[end:]
practice.write_text(s,encoding="utf-8")
sources=S/"sources.html";s=sources.read_text(encoding="utf-8")
start=s.index("<h2>Community reading.");end=s.index("<h2>Notes from the field.",start)
s=s[:start]+'<h2>Community reading.</h2>'+row("14","library.html","Read the community library","Full licensed source readings and independent technical notes")+row("360","exams.html","Integrated original practice sets","Utkarsh Agarwal & contributors · MIT")+row("06","labs.html","Independent field labs","Original Archread exercises, aderegil linked only")+'<p>'+ext(CEVO,"Cevo Australia")+' and '+ext(DN,"dnacenta")+' are referenced for comparison, with original Archread explanations; their original text and artwork are not republished without a clear license.</p><p>'+ext(SAQ,"Saqif")+' · seven volumes, CC BY 4.0. '+ext(UA,"Utkarsh Agarwal")+' · seven readings and six practice sets, MIT. The source snapshots are pinned; their original wording and authorship remain identifiable. Archread adapts presentation and adds bilingual orientation, not a full translation. '+ext(AD,"aderegil")+' · CC BY-NC-ND 4.0, source linked without adapting its code or text.</p><p><a href="assets/UTKARSH-LICENSE.txt">MIT copyright and license</a> · '+ext("https://creativecommons.org/licenses/by/4.0/","CC BY 4.0")+'</p>'+s[end:]
s=re.sub(r'<p class="smallnote">This is a first study edition:.*?</p>', '<p class="smallnote">Full reading and practice edition: the original 30 core and 30 applied readings, 30 deeper field notes, 14 licensed source readings, 6 original field labs, 42 Archread questions and 360 community practice questions including two timed mocks. External material has not received a complete independent technical review or full Vietnamese translation. No pass guarantee.</p>',s)
sources.write_text(s,encoding="utf-8")
for i in range(1,6):
    file=f"domain-{i}.html"
    text=(S/file).read_text(encoding="utf-8")
    footer='<footer class="bookfooter">'
    if footer in text:
        (S/file).write_text(text.replace(footer,'<section class="homepart"><div class="label">Further reading</div><h2>Community perspectives.</h2>'+row("—",f"utkarsh-{i}.html","Read the extended domain guide","Full licensed source reading")+row("—","library.html","All community readings","Choose a source or practice path")+'</section>'+footer,1),encoding="utf-8")

# Navigation and stylesheet for every page. Version the assets to avoid stale v1 service-worker hits.
newnav='<a href="library.html" class="">Community library</a><a href="exams.html" class="">Practice exams</a><a href="labs.html" class="">Field labs</a>'
for f in S.glob("*.html"):
    text=f.read_text(encoding="utf-8")
    text=re.sub(r'(<a href="sources\.html" class="(?:active)?">Sources</a>)',newnav+r'\1',text)
    text=text.replace('<link rel="stylesheet" href="assets/reader.css">','<link rel="stylesheet" href="assets/reader.css"><link rel="stylesheet" href="assets/full.css?v=2">')
    text=text.replace('src="assets/reader.js"','src="assets/reader.js?v=2"').replace('src="assets/search-index.js"','src="assets/search-index.js?v=2"')
    f.write_text(text,encoding="utf-8")
# Search the expanded knowledge, but never the timed question answers.
(S/"assets/search-index.js").write_text("window.ARCHREAD_INDEX="+inert_json(b.index)+";\n",encoding="utf-8")
# Add all generated pages and assets to an updated offline cache.
sw=(S/"sw.js").read_text(encoding="utf-8")
files=["./"+f.name for f in sorted(S.glob("*.html"))]+["./"+str(f.relative_to(S)) for f in sorted((S/"assets").glob("*")) if f.is_file()]+["./manifest.webmanifest","./assets/reader.js?v=2","./assets/search-index.js?v=2","./assets/full.css?v=2"]
version=hashlib.sha256("".join(hashlib.sha256((S/x[2:].split("?")[0]).read_bytes()).hexdigest() for x in files).encode()).hexdigest()[:12]
sw=re.sub(r'const CACHE="[^"]+";const FILES=\[.*?\];','const CACHE="archread-full-'+version+'";const FILES='+json.dumps(files)+';',sw,count=1)
(S/"sw.js").write_text(sw,encoding="utf-8")
summary={"edition":"full","pages":len(list(S.glob("*.html"))),"core":30,"applied":30,"expanded":len(deep),"community_readings":len(catalog),"field_labs":len(labs),"original_questions":42,"community_questions":360,"guided_questions":240,"timed_mock_questions":120,"glossary":len(entries),"mock_sets":[2,3]}
(S/"edition.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False))
