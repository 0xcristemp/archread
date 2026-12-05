"""Study navigation layer. Preserve the 105 existing routes and their content."""
import hashlib, html, json, re
from urllib.parse import urlsplit
import vi as v

S,b=v.S,v.b
e=html.escape
read,write=v.read,v.write
ids=list(v.virows)
assert len(ids)==30
steps=[{"key":b.url(i,a).removesuffix(".html"),"url":b.url(i,a),"objective":i,"phase":"apply" if a else "learn","domain":int(i[0]),"title":v.virows[i][0]} for i in ids for a in (False,True)]
byfile={x["url"]:x for x in steps}
plan=v.f.inert_json(steps)
domain_titles={i+1:t for i,t in enumerate(v.domains)}
titles={**v.navtitles,**{f"domain-{i}.html":t for i,t in domain_titles.items()}}
titles["index.html"]="Lộ trình học"
titles["practice.html"]="Tình huống thực tế"
for n,r in v.casevi.items():titles[f"case-{n}.html"]=r[0]
for ident,r in v.community.items():titles[ident+".html"]=r[0]
for n in range(1,7):titles[f"exam-{n}.html"]={1:"Foundations · song ngữ",2:"Mock A",3:"Mock B",4:"Bộ nâng cao 4",5:"Bộ nâng cao 5",6:"Bộ nâng cao 6"}[n]

def a(href,label,cls="",attrs=""):
    return '<a href="'+e(href,quote=True)+'"'+(' class="'+e(cls)+'"' if cls else '')+(' '+attrs if attrs else '')+'>'+e(label)+'</a>'
def nav_a(path,href,label=None,cls=""):
    active=path==href
    return a(href,label or titles.get(href,href),("active "+cls).strip() if active else cls,'aria-current="page"' if active else "")
def step_key(i,ap=False):return b.url(i,ap).removesuffix(".html")
def state(i,ap=False):
    return '<span class="study-step-status" data-study-status="'+step_key(i,ap)+'" aria-hidden="true"></span>'
def pair_link(path,i,ap=False,classes=""):
    href=b.url(i,ap); key=step_key(i,ap)
    attrs='data-study-step="'+key+'"'+(' aria-current="page"' if href==path else '')
    return '<a class="study-step-link '+classes+'" href="'+href+'" '+attrs+'><span>'+("Vận dụng" if ap else "Lý thuyết")+'</span>'+state(i,ap)+'</a>'
def domain_count(d):
    total=sum(x.startswith(str(d)+".") for x in ids)
    return '<span class="study-domain-count" data-study-domain="'+str(d)+'">0/'+str(total)+'</span>'
def domain_list(path,d,compact=False):
    irows=[]
    for i in ids:
        if int(i[0])!=d:continue
        current=path in (b.url(i),b.url(i,True))
        title=v.virows[i][0]
        target=b.url(i)
        if compact:
            # Both study steps available directly in the current domain.
            irows.append('<div class="study-rail-objective'+(' is-current' if current else '')+'"><a href="'+target+'" class="study-rail-title"'+(' aria-current="page"' if path==target else '')+'><span>'+i+'</span> '+e(title)+'</a><div class="study-rail-pair">'+pair_link(path,i)+pair_link(path,i,True)+'</div></div>')
        else:
            irows.append('<article class="study-objective" id="objective-'+i.replace(".","-")+'"><div class="study-objective-number">'+i+'</div><div class="study-objective-body"><h3>'+a(target,title)+'</h3><p class="study-en-title" lang="en">'+e(b.core[i][0])+'</p><div class="study-objective-pair">'+pair_link(path,i)+pair_link(path,i,True)+'</div></div></article>')
    return "".join(irows)
def global_navigation(path,domain=None):
    n='<div class="study-nav-group"><div class="label">Lộ trình chính</div>'+nav_a(path,"index.html","Trang học")+'<a href="learn-1-1.html" data-study-resume="true" class="study-resume-nav">Học tiếp →</a>'
    for d,t in domain_titles.items():
        href=f"domain-{d}.html"
        current=domain==d or path==href
        n+='<div class="study-nav-domain'+(' is-current' if current else '')+'"><a href="'+href+'"'+(' aria-current="page"' if path==href else '')+'><span class="study-nav-number">'+f"{d:02}"+'</span><span>'+e(t)+'</span>'+domain_count(d)+'</a>'
        if current:
            n+='<details class="study-nav-outline" open><summary>Danh sách bài học</summary>'+domain_list(path,d,True)+'</details>'
        n+='</div>'
    n+='</div>'
    for label,links in [
        ("Chuẩn bị & thực hành",["mental.html","english.html","practice.html","labs.html","exams.html","reading-workshop.html"]),
        ("Ôn tập & tra cứu",["review.html","atlas.html","glossary.html","library.html","saved.html","search.html","sources.html"])]:
        n+='<div class="study-nav-group"><div class="label">'+e(label)+'</div>'+''.join(nav_a(path,x) for x in links)+'</div>'
    return n
def context(path):
    if path in byfile:
        st=byfile[path]
        return st["domain"],"domain-"+str(st["domain"])+".html",domain_titles[st["domain"]]
    m=re.fullmatch(r"domain-([1-5])\.html",path)
    if m:return int(m[1]),None,None
    for prefix,parent in [("case-","practice.html"),("exam-","exams.html"),("saqif-","library.html"),("utkarsh-","library.html")]:
        if path.startswith(prefix):return None,parent,titles[parent]
    if path=="reading-workshop.html":return None,"english.html",titles["english.html"]
    return None,None,None
def crumb(path,parent=None,parent_label=None,objective=None):
    if path=="index.html":return ""
    n='<nav class="study-crumb" aria-label="Đường dẫn trang">'+a("index.html","Lộ trình học")
    if parent:n+='<span aria-hidden="true">/</span>'+a(parent,parent_label)
    if objective:n+='<span aria-hidden="true">/</span><span aria-current="location">'+e("Bài "+objective)+'</span>'
    elif path.startswith("domain-"):n+='<span aria-hidden="true">/</span><span aria-current="location">Domain '+path[7]+'</span>'
    return n+'</nav>'
def progress_block(d=None):
    attr=' data-study-progress="'+str(d or 0)+'"'
    return '<div class="study-progress"'+attr+'><div class="study-progress-label"><span>'+("Tiến độ domain" if d else "Tiến độ học")+'</span><span data-study-progress-text>0/'+str(sum(x.startswith(str(d)+".") for x in ids)*2 if d else 60)+' bước</span></div><div class="study-progress-track" role="progressbar" aria-label="Số bước đã đánh dấu hoàn thành" aria-valuemin="0" aria-valuemax="'+str(sum(x.startswith(str(d)+".") for x in ids)*2 if d else 60)+'" aria-valuenow="0"><span data-study-progress-fill></span></div><p class="study-progress-note" data-study-topic-text>Chưa đánh dấu chủ đề nào.</p></div>'
def step_label(st):
    return st["objective"]+" · "+("Lý thuyết" if st["phase"]=="learn" else "Vận dụng")
def adjacent(st,delta):
    i=steps.index(st)+delta
    return steps[i] if 0<=i<len(steps) else None
def lesson_nav(path,st,where):
    ident,d=st["objective"],st["domain"]
    prev,nxt=adjacent(st,-1),adjacent(st,1)
    before=(prev["url"],"← "+step_label(prev)) if prev else ("domain-1.html","← Mục lục Domain 1")
    after=(nxt["url"],step_label(nxt)+" →") if nxt else ("practice.html","Tình huống thực tế →")
    if where=="top":
        return '<section class="study-lesson-nav" aria-label="Điều hướng bài học">'+crumb(path,f"domain-{d}.html#objective-"+ident.replace(".","-"),"Domain "+str(d),ident)+'<div class="study-lesson-context"><span>Chủ đề '+str(ids.index(ident)+1)+' / 30</span><span>'+("Bước 1 / 2" if st["phase"]=="learn" else "Bước 2 / 2")+'</span></div><nav class="study-pair-tabs" aria-label="Hai bước của chủ đề">'+pair_link(path,ident)+pair_link(path,ident,True)+'</nav><nav class="study-inline-nav" aria-label="Chuyển bài">'+a(*before)+a(*after)+'</nav></section>'
    return '<section class="study-finish" aria-label="Hoàn thành và chuyển bài"><div class="label">Sau khi học</div><h2>Tiếp tục lộ trình.</h2><p class="smallnote">Chỉ đánh dấu hoàn thành khi bạn đã hiểu '+("nguyên lý và tự trả lời phần ôn nhớ." if st["phase"]=="learn" else "tình huống và lời giải. Có thể quay lại bất kỳ lúc nào.")+'</p><button type="button" class="study-toggle" data-study-toggle="'+st["key"]+'" aria-pressed="false" hidden>Đánh dấu đã học</button><div class="study-finish-links">'+a(before[0],before[1],"study-secondary")+a(after[0],("Hoàn thành & sang vận dụng →" if st["phase"]=="learn" else "Hoàn thành & học tiếp →"),"study-primary",'data-study-complete="'+st["key"]+'"')+'</div><p class="smallnote">'+a(f"domain-{d}.html#objective-"+ident.replace(".","-"),"Xem lại mục lục Domain "+str(d))+'</p><noscript><p class="smallnote">Bạn vẫn chuyển bài được khi tắt JavaScript, nhưng tiến độ không lưu.</p></noscript></section>'
def mobile_dock(st):
    ident,d=st["objective"],st["domain"]
    prev,nxt=adjacent(st,-1),adjacent(st,1)
    back=(prev["url"],"Lý thuyết" if st["phase"]=="apply" else prev["objective"]) if prev else ("domain-1.html","Mục lục")
    forward=(nxt["url"],"Vận dụng" if st["phase"]=="learn" else "Bài "+nxt["objective"]) if nxt else ("practice.html","Thực hành")
    return '<nav class="study-dock" aria-label="Điều hướng nhanh trên điện thoại">'+a(back[0],"← "+back[1])+a(f"domain-{d}.html#objective-"+ident.replace(".","-"),"Mục lục")+a(forward[0],forward[1]+" →","study-dock-next")+'</nav>'
def strip_pager(body):
    return re.sub(r'<nav class="pager"[^>]*>.*?</nav>',"",body,flags=re.S)
def replace_main(path,body):
    s,m,_=v.main_parts(path)
    write(path,s[:m.start(2)]+body+s[m.end(2):])

# Home is an ordered route rather than a catalogue. Preserve the cover illustration.
_,_,old=v.main_parts("index.html")
figure=re.search(r'<svg class="cover-drawing".*?</svg>',old,re.S)
home='<header class="cover study-cover"><div class="lesson-meta"><span class="chapter-id">Sổ tay CCAR-F / EN–VI</span><span class="readtime">Vietnamese Reader · Study path</span></div><h1>The Architecture<br>of Claude<span class="period">.</span></h1><p class="dek">Hiểu kiến trúc bằng tiếng Việt.<br>Suy luận bằng tiếng Anh.</p>'+(figure[0] if figure else "")+'<p class="cover-intro">Học 30 chủ đề theo thứ tự: đọc lý thuyết, luyện tình huống, rồi học tiếp. Dùng thư viện khi cần đọc sâu.</p><div class="study-start">'+a("learn-1-1.html","Bắt đầu bài 1.1 →","study-primary",'data-study-resume="true"')+'<span class="study-resume-caption" data-study-resume-caption>Bài 1.1 · Vòng lặp agent</span></div>'+progress_block()+'</header><div class="editionline"><span>30 chủ đề · 60 bước học</span><span>402 câu hỏi · 2 đề thi thử</span></div>'
home+='<section><div class="label">Trước khi bắt đầu · đọc khi cần</div><h2>Chuẩn bị.</h2>'+v.row("00","mental.html","Tư duy kiến trúc","12 mental models để nhận diện nguyên lý")+v.row("EN","english.html","Tiếng Anh chuyên ngành","Không cần học hết từ vựng trước khi bắt đầu")+'</section><section class="homepart"><div class="label">01 / Lộ trình chính</div><h2>Năm domain.</h2><p class="smallnote">Trong mỗi chủ đề: Lý thuyết → Vận dụng → chủ đề tiếp theo. Hai bước phải được đánh dấu riêng để tính hoàn thành.</p><div class="study-home-domains">'
for d,t in domain_titles.items():
    home+='<article class="study-home-domain"><span class="index-num">'+f"{d:02}"+'</span><div><h3>'+a(f"domain-{d}.html",t)+'</h3><p class="smallnote">'+str(sum(x.startswith(str(d)+".") for x in ids))+' chủ đề · '+str(b.D[d-1][1])+'% blueprint</p></div>'+domain_count(d)+'</article>'
home+='</div></section><section class="homepart"><div class="label">02 / Sau khi học năm domain</div><h2>Thực hành.</h2>'+v.row("06","practice.html","Sáu tình huống thực tế","Vận dụng nhiều nguyên lý vào cùng một hệ thống")+v.row("06","labs.html","Bài thực hành bằng code","Bài tập độc lập và acceptance checks")+v.row("60","exam-1.html","Foundations · Luyện đề song ngữ","Mở bản dịch khi cần")+v.row("—","exams.html","Các bộ đề nâng cao & mock","Bộ 4–6 trước, dành Mock A/B cho cuối")+'</section><section class="homepart"><div class="label">03 / Tra cứu bất kỳ lúc nào</div><h2>Đọc sâu và ôn lại.</h2>'+v.row("14","library.html","Thư viện kiến thức","Bản đọc tổng hợp tiếng Việt và nguyên bản English")+v.row("30","atlas.html","Bản đồ quyết định","So sánh khi nào chọn cơ chế nào")+v.row("05","review.html","Ôn tập nhanh","Tự nhớ lại nguyên lý theo domain")+v.row("EN","glossary.html","Từ điển EN–VI","Tìm thuật ngữ trong ngữ cảnh")+v.row("08","reading-workshop.html","Luyện đọc câu hỏi","Đọc despite, unless, select two…")+v.row("—","saved.html","Bài đã lưu","Những bài cần quay lại")+v.row("—","sources.html","Nguồn và biên tập","Phạm vi bản dịch, giấy phép và tài liệu chính thức")+'</section>'
replace_main("index.html",home)
# Domain pages: a single stable list with both steps visible, regardless of reading language.
for d,title in domain_titles.items():
    path=f"domain-{d}.html"
    body=crumb(path)+v.vh("Domain "+str(d)+" / "+str(b.D[d-1][1])+"% blueprint",title+".",v.domainlead[d-1],"Lý thuyết · Vận dụng")
    body+=progress_block(d)+'<div class="study-domain-intro"><p class="smallnote">Bấm tên bài hoặc Lý thuyết để học nguyên lý; bấm Vận dụng để làm tình huống. Dấu ✓ nghĩa là bạn đã đánh dấu bước đó hoàn thành.</p></div><div class="study-objective-list">'+domain_list(path,d)+'</div><section class="homepart"><div class="label">Kết thúc domain</div><h2>Ôn và đọc sâu.</h2>'+v.row("—","review.html#d"+str(d),"Ôn nhanh domain","Tự giải thích trước khi mở lời giải")+v.row("—",f"utkarsh-{d}.html","Đọc sâu khi cần","Tài liệu cộng đồng đã biên tập")+'</section>'
    prev="index.html" if d==1 else f"domain-{d-1}.html"
    nxt="practice.html" if d==5 else f"domain-{d+1}.html"
    body+='<nav class="study-reference-pager" aria-label="Chuyển domain">'+a(prev,"← "+("Lộ trình" if d==1 else "Domain "+str(d-1)))+a(nxt,("Tình huống thực tế" if d==5 else "Domain "+str(d+1))+" →")+'</nav>'
    replace_main(path,body)
# Existing article content stays intact except replaced previous/next navigation.
for path,st in byfile.items():
    _,_,old=v.main_parts(path)
    body=lesson_nav(path,st,"top")+strip_pager(old)+lesson_nav(path,st,"bottom")
    # Ensure the old contextual link does not lead a second, ambiguous route.
    replace_main(path,body)

# References and practice: stable parent, local previous/next; no fixed dock on exams.
for path in titles:
    if path=="index.html" or path.startswith("domain-") or path in byfile or not (S/path).exists():continue
    _,_,old=v.main_parts(path)
    d,parent,label=context(path)
    body=crumb(path,parent,label)+strip_pager(old)
    links=[]
    if path.startswith("case-"):
        n=int(path[5:-5]);links=[(f"case-{n-1}.html" if n>1 else "practice.html","← "+("Tình huống "+str(n-1) if n>1 else "Tất cả tình huống")),(f"case-{n+1}.html" if n<6 else "labs.html",("Tình huống "+str(n+1) if n<6 else "Bài thực hành")+" →")]
    elif path.startswith(("saqif-","utkarsh-")):links=[("library.html","← Thư viện kiến thức"),("index.html","Lộ trình học →")]
    elif path.startswith("exam-"):links=[("exams.html","← Tất cả bộ đề")]
    elif path=="mental.html":links=[("index.html","← Lộ trình học"),("learn-1-1.html","Bắt đầu bài 1.1 →")]
    elif path=="english.html":links=[("index.html","← Lộ trình học"),("reading-workshop.html","Luyện đọc câu hỏi →")]
    elif path=="reading-workshop.html":links=[("english.html","← Tiếng Anh chuyên ngành"),("exam-1.html","Luyện đề Foundations →")]
    else:links=[("index.html","← Lộ trình học")]
    body+='<nav class="study-reference-pager" aria-label="Điều hướng cuối trang">'+''.join(a(h,l) for h,l in links)+'</nav>'
    replace_main(path,body)

# Consistent global navigation. Keep existing header controls and settings IDs.
for file in sorted(S.glob("*.html")):
    path=file.name
    s=read(path)
    d,_,_=context(path)
    globalnav=global_navigation(path,d)
    s,count=re.subn(r'<nav aria-label="Book navigation">.*?</nav>',lambda m:'<nav aria-label="Book navigation" class="study-global-nav">'+globalnav+'</nav>',s,count=1,flags=re.S)
    assert count==1,path
    s,count=re.subn(r'<aside class="rail">.*?</aside>',lambda m:'<aside class="rail study-rail"><div class="label">Mục lục học tập</div><nav aria-label="Section navigation" class="study-global-nav">'+globalnav+'</nav><p class="source-note">Hiểu bằng tiếng Việt.<br>Suy luận bằng tiếng Anh.</p></aside>',s,count=1,flags=re.S)
    assert count==1,path
    s=s.replace('aria-label="Contents"','aria-label="Mục lục học tập"').replace('aria-label="Search"','aria-label="Tìm kiếm"').replace('aria-label="Reading settings"','aria-label="Cài đặt đọc"')
    s=s.replace('>Mục lục ↑</a>','>Lộ trình học ↑</a>').replace('>Vietnamese Reader</div>','>Mục lục học tập</div>')
    s=s.replace("assets/reader.js?v=3","assets/reader.js?v=4").replace("assets/full.css?v=3","assets/full.css?v=4").replace("assets/vi.css?v=3","assets/vi.css?v=4").replace("assets/reader-vi.js?v=3","assets/reader-vi.js?v=4").replace("assets/search-index.js?v=3","assets/search-index.js?v=4").replace("assets/exam.js?v=3","assets/exam.js?v=4")
    s=s.replace("</head>",'<link rel="stylesheet" href="assets/study.css?v=4"><script src="assets/study.js?v=4" defer></script></head>',1)
    if path in byfile:
        s=s.replace('<body data-page=', '<body class="study-lesson-page" data-page=',1)
        s=s.replace("</body>",mobile_dock(byfile[path])+"</body>",1)
    s=s.replace("</body>",'<script type="application/json" id="study-plan">'+plan+'</script></body>',1)
    write(path,s)

# Search index keeps prior bilingual text and stable links. No mock answers added.
summary=json.loads(read("edition.json"))
summary.update(navigation_revision=4,study_objectives=30,study_steps=60,study_progress="explicit local completion; not inferred from page visits")
write("edition.json",json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
sw=read("sw.js")
assets=["./"+str(x.relative_to(S)) for x in sorted((S/"assets").glob("*")) if x.is_file()]
files=sorted(set(["./"+x.name for x in S.glob("*.html")]+assets+["./manifest.webmanifest"]+["./assets/"+x+"?v=4" for x in ["reader.js","search-index.js","full.css","vi.css","reader-vi.js","exam.js","study.css","study.js"]]))
# Include HTML hashes and every versioned asset in the cache revision.
digest=hashlib.sha256("".join(hashlib.sha256((S/urlsplit(x[2:]).path).read_bytes()).hexdigest() for x in files).encode()).hexdigest()[:12]
sw,count=re.subn(r'const CACHE="[^"]+";const FILES=\[.*?\];','const CACHE="archread-study-'+digest+'";const FILES='+json.dumps(files)+';',sw,count=1)
assert count==1
write("sw.js",sw)
print(json.dumps(summary,ensure_ascii=False))
