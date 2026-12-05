"""Vietnamese reader edition: Vietnamese-first editorial path with the complete English original retained."""
import hashlib, html, json, re
from pathlib import Path
from urllib.parse import urlsplit
import full as f

b=f.b
S,C=b.S,b.C
e=html.escape
p=b.p
link=b.link
ext=b.ext
virows={r[0]:r[1:] for r in b.load("vi-lessons.txt",11)}
casevi={r[0]:r[1:] for r in b.load("vi-cases.txt",5)}
casequiz={r[0]:r[1:] for r in b.load("vi-case-questions.txt",5)}
community={r[0]:r[1:] for r in b.load("vi-community.txt",5)}
labvi={r[0]:r[1:] for r in b.load("vi-labs.txt",4)}
examvi={int(r[0]):r[1:] for r in b.load("vi-exam-1.txt",5)}
deep={r[0]:r[1:] for r in f.deep}
assert set(virows)==set(b.core)==set(b.app)
assert set(community)=={m["id"] for m in f.catalog}
assert len(casequiz)==12 and len(examvi)==60
domains=["Kiến trúc agent và điều phối","Thiết kế tool và tích hợp MCP","Cấu hình và workflow Claude Code","Prompt engineering và structured output","Context và độ tin cậy"]
navtitles={"index.html":"Mục lục","english.html":"Tiếng Anh chuyên ngành","mental.html":"Tư duy kiến trúc","practice.html":"Tình huống thực tế","atlas.html":"Bản đồ quyết định","review.html":"Ôn tập nhanh","glossary.html":"Từ điển EN–VI","saved.html":"Bài đã lưu","search.html":"Tìm kiếm","sources.html":"Nguồn và biên tập","library.html":"Thư viện kiến thức","exams.html":"Luyện đề & thi thử","labs.html":"Bài thực hành","reading-workshop.html":"Luyện đọc câu hỏi"}
domainlead=[
"Hiểu cách model quyết định bước tiếp theo, phân rã công việc và kiểm soát hành động có hệ quả.",
"Thiết kế interface để model chọn đúng công cụ; phân biệt lỗi, phạm vi quyền và kết nối MCP.",
"Đặt hướng dẫn đúng phạm vi, chọn plan hay execution, và xây quy trình kiểm chứng code.",
"Viết tiêu chí rõ, dùng ví dụ đúng chỗ, ràng buộc format và kiểm chứng dữ liệu.",
"Giữ dữ kiện quan trọng, xử lý mơ hồ, công bố thất bại và đánh giá theo rủi ro."
]
def read(path):
    return (S/path).read_text(encoding="utf-8")
def write(path,text):
    (S/path).write_text(text,encoding="utf-8")
def main_parts(path):
    s=read(path)
    m=re.search(r'(<main\b[^>]*\bid="main"[^>]*>)(.*?)(<footer class="bookfooter">.*?</main>)',s,re.S)
    if not m:raise ValueError("Main element not found: "+path)
    return s,m,m[2]
def update_index(path,title,body=None):
    item=next(x for x in b.index if x["url"]==path)
    item["title"]=title
    if body is not None:
        item["text"]=(item["text"]+" "+html.unescape(re.sub("<[^>]+>"," ",body)))[:100000]
def setmain(path,title,body,index=True):
    s,m,old=main_parts(path)
    s=s[:m.start(2)]+body+s[m.end(2):]
    s=re.sub(r"<title>.*?</title>","<title>"+e(title)+" — Archread</title>",s,count=1,flags=re.S)
    write(path,s)
    update_index(path,title,body if index else None)
def vp(text,cls=""):
    return p(text,"vi",cls)
def vh(k,title,dek="",right=""):
    return '<header class="vi-heading" lang="vi"><div class="lesson-meta"><span class="chapter-id">'+e(k)+'</span><span class="readtime">'+e(right)+'</span></div><h1>'+e(title)+'</h1>'+(vp(dek,"dek") if dek else "")+"</header>"
def section(label,title,body):
    return '<section class="vi-section"><div class="label">'+e(label)+'</div><h2>'+e(title)+'</h2>'+body+"</section>"
def details(label,body,cls=""):
    return '<details'+(' class="'+cls+'"' if cls else '')+'><summary>'+e(label)+'</summary><div class="detailsbody">'+body+"</div></details>"
def row(n,href,title,desc):
    return f.row(n,href,title,desc)
def pair(vi,en):
    return '<div class="reading-mode" role="group" aria-label="Ngôn ngữ đọc"><span class="label">Ngôn ngữ</span><div class="mode-options"><button type="button" data-reading-mode="vi" aria-pressed="true">Tiếng Việt</button><button type="button" data-reading-mode="both" aria-pressed="false">Song ngữ</button><button type="button" data-reading-mode="en" aria-pressed="false">English</button></div></div><div class="edition-panel" data-reading-panel="vi" lang="vi">'+vi+'</div><div class="edition-panel" data-reading-panel="en" lang="en" hidden><p class="edition-divider label">English · original / extended reading</p>'+en+'</div>'
def translated_fig(old,caption):
    m=re.search(r'<figure\b[^>]*class="figure"[^>]*>.*?</figure>',old,re.S)
    if not m:return ""
    fig=m[0]
    ids=re.findall(r'\bid="([^"]+)"',fig)
    for ident in ids:
        fig=fig.replace('id="'+ident+'"','id="vi-'+ident+'"').replace('url(#'+ident+')','url(#vi-'+ident+')').replace('href="#'+ident+'"','href="#vi-'+ident+'"')
    fig=re.sub(r'<figcaption>.*?</figcaption>',"<figcaption>"+e(caption)+"</figcaption>",fig,count=1,flags=re.S)
    return fig.replace("Architecture at a glance","Sơ đồ kiến trúc")
def lessonlinks(ids):
    return '<div class="related">'+''.join(link(b.url(x),x+" · "+virows[x][0]) for x in ids if x in virows)+"</div>"
def vi_vocab(vocab):
    return '<dl class="vocab">'+''.join('<dt lang="en">'+e(a)+'</dt><dd lang="vi">'+e(v)+'</dd>' for a,v in (x.split(" = ",1) for x in vocab.split("; ") if " = " in x))+'</dl>'
def biquiz(form,stem,options,answer,reasons):
    # Exactly one interactive form and one set of answer values. Translation is a disclosure.
    m=re.search(r'data-answer="([^"]+)"',form)
    assert m and m[1]==answer,(m[1] if m else "",answer)
    aid=details("Dịch câu hỏi và 4 lựa chọn",vp(stem)+'<ol type="A" class="translated-options">'+''.join("<li>"+e(x)+"</li>" for x in options)+"</ol>","quiz-translation")
    form=form.replace("<fieldset>",aid+"<fieldset>",1)
    rationale='<div class="vi-rationale" lang="vi"><div class="label">Giải thích tiếng Việt</div>'+''.join('<p><strong>'+a+' · '+("Đúng" if a in answer.split(",") else "Không phù hợp")+'</strong> — '+e(t)+'</p>' for a,t in zip("ABCD",reasons))+"</div>"
    form=form.replace('<div class="feedback" hidden>','<div class="feedback" hidden>'+rationale,1)
    return form
def oldforms(old):
    return re.findall(r'<form class="quiz"\b[^>]*>.*?</form>',old,re.S) or re.findall(r'<form class="quiz"[^>]*>.*?</form>',old,re.S)
def removeforms(old):
    return re.sub(r'<form class="quiz"[^>]*>.*?</form>',"",old,flags=re.S)

# 30 complete Vietnamese core lessons; the English extended readings remain intact.
for ident,(title,idea,example,counter,recall,reply,stem,opts,answer,why) in virows.items():
    d=int(ident[0])
    assert answer==b.app[ident][6],(ident,answer,b.app[ident][6])
    path=b.url(ident)
    _,_,old=main_parts(path)
    en,dev,code=deep[ident]
    _,_,basevi,vocab,trap,_,_=b.core[ident]
    intro=vh(ident+" / Domain "+str(d),title+".",b.core[ident][0],"5–8 phút")
    intro+=section("01 / Bản chất","Hiểu nguyên lý.",vp(idea)+vp(basevi))
    intro+=translated_fig(old,"Đọc sơ đồ từ đầu vào tới quyết định. Các nhãn tiếng Anh giúp nhận diện thuật ngữ trong đề. "+title+".")
    intro+=section("02 / Ví dụ thực tế","Từ ý tưởng đến hệ thống.",vp(example))
    intro+=section("03 / Đi sâu kỹ thuật","Cơ chế thực thi.",vp(dev)+'<div class="label">Pseudocode minh họa · không phải SDK signature</div><pre class="technical-example"><code>'+e(code)+'</code></pre>')
    intro+=section("04 / Ranh giới quyết định","Khi nào đáp án thay đổi?",vp(counter)+'<blockquote class="statement" lang="vi">'+e(trap)+'</blockquote>')
    intro+=section("05 / Tiếng Anh của đề","Thuật ngữ cần nhớ.",vi_vocab(vocab))
    intro+=section("06 / Active recall","Tự giải thích trước khi xem.",vp(recall)+details("Mở lời giải",vp(reply))+'<p class="next-reading">'+link(b.url(ident,True),"Luyện câu hỏi →")+'</p>')
    intro+='<footer class="references"><div class="label">Đọc sâu & nguồn</div>'+link("utkarsh-"+str(d)+".html","Tài liệu domain · bản đọc tiếng Việt")+' · '+link("library.html","Thư viện")+'</footer>'
    setmain(path,title,pair(intro,old))
    # Paired applied reading keeps one shared English question with Vietnamese help.
    ap=b.url(ident,True)
    _,_,oldap=main_parts(ap)
    forms=oldforms(oldap);assert len(forms)==1,ap
    aid=vh(ident+" / Vận dụng",title+" — vận dụng.","Đọc tình huống bằng tiếng Anh, mở bản dịch khi cần.","4–6 phút")
    aid+=section("Tình huống","Hình dung hệ thống.",vp(example)+vp(b.app[ident][3]))
    aid+=section("Điều làm đổi đáp án","Kiểm tra ràng buộc.",vp(counter))
    aid+='<p class="smallnote">'+link(path,"Quay lại bài nguyên lý →")+'</p>'
    shared='<section class="vi-section"><div class="label">Practice / Luyện đề</div><h2>Thử quyết định.</h2>'+biquiz(forms[0],stem,opts.split("~"),answer,why.split("~"))+"</section>"
    setmain(ap,title+" — vận dụng",pair(aid,removeforms(oldap))+shared)

# Five domain maps and a short route through the book.
for d,name in enumerate(domains,1):
    path=f"domain-{d}.html"
    _,_,old=main_parts(path)
    body=vh(f"Domain {d} / {b.D[d-1][1]}% blueprint",name+".",domainlead[d-1],"Tiếng Việt · English")
    body+='<div class="intro">'+vp("Mỗi mục có bài nguyên lý và bài vận dụng. Đọc tiếng Việt để hiểu cơ chế; đổi English để làm quen văn phong đề. Không cần đọc mọi nguồn lặp lại.")+'</div><div class="chapter-list">'
    for ident,r in virows.items():
        if ident.startswith(str(d)+"."):
            body+='<div class="chapter-row"><span class="index-num">'+ident+'</span><div><a class="chapter-title" href="'+b.url(ident)+'">'+e(r[0])+'</a><span class="sub-link" lang="en">'+e(b.core[ident][0])+'</span><a class="sub-link" href="'+b.url(ident,True)+'">Luyện tình huống →</a></div></div>'
    body+='</div>'+section("Đọc sâu","Nguồn đã biên tập.",row("—",f"utkarsh-{d}.html","Bản đọc tổng hợp domain","Bản gốc English trong cùng trang")+row("—","library.html","Thư viện kiến thức","Chọn theo chủ đề, không cần đọc lặp"))+ '<p>'+link("review.html#d"+str(d),"Ôn tập domain →")+"</p>"
    setmain(path,name,pair(body,old))

# Vietnamese-first cover. Keep the existing editorial cover geometry, type and illustration.
_,_,old=main_parts("index.html")
fig=re.search(r'<svg class="cover-drawing".*?</svg>',old,re.S)
hero='<header class="cover"><div class="lesson-meta"><span class="chapter-id">Sổ tay CCAR-F / EN–VI</span><span class="readtime">Vietnamese Reader · Final</span></div><h1>The Architecture<br>of Claude<span class="period">.</span></h1><p class="dek" lang="vi">Hiểu kiến trúc bằng tiếng Việt.<br>Đọc đề và suy luận bằng tiếng Anh.</p>'+(fig[0] if fig else "")+'<p class="cover-intro" lang="vi">Một lộ trình học duy nhất, từ nguyên lý đến bài thi thử. Các thuật ngữ kỹ thuật vẫn giữ nguyên để bạn quen dần với đề thật.</p><a class="start" href="learn-1-1.html">Bắt đầu học →</a><a class="continue" id="continue" href="learn-1-1.html" hidden>Đọc tiếp →</a></header><div class="editionline"><span>30 mục tiêu · 60 bài học</span><span>402 câu luyện tập · 2 đề thi thử</span></div>'
hero+='<section><div class="label">01 / Hiểu kiến trúc</div><h2>Đọc để hiểu.</h2><div class="chapter-list">'+row("00","mental.html","Tư duy của architect","12 nguyên tắc giúp chọn đúng thiết kế")+row("EN","english.html","Tiếng Anh chuyên ngành","Cụm từ, điều kiện và cách đọc câu hỏi")
for d,name in enumerate(domains,1):
    hero+=row(f"{d:02}",f"domain-{d}.html",name,f"{sum(i.startswith(str(d)+'.') for i in virows)} mục tiêu · {b.D[d-1][1]}% blueprint")
hero+='</div></section><section class="homepart"><div class="label">02 / Đọc sâu và thực hành</div><h2>Đưa nguyên lý vào hệ thống.</h2><div class="chapter-list">'+row("14","library.html","Thư viện kiến thức","14 bản đọc tổng hợp tiếng Việt + nguyên bản English")+row("06","practice.html","Sáu tình huống thực tế","12 câu hỏi case study và 30 câu vận dụng")+row("06","labs.html","Bài thực hành độc lập","Làm bằng fixture, code và acceptance test")+'</div></section><section class="homepart"><div class="label">03 / Chuẩn bị cho kỳ thi</div><h2>Luyện cách ra quyết định.</h2><div class="chapter-list">'+row("60","exam-1.html","Foundations · Luyện đề song ngữ","Câu hỏi English, bản dịch khi cần, giải thích tiếng Việt")+row("360","exams.html","Toàn bộ bộ đề và hai mock","Bộ nâng cao, đánh dấu câu, thi thử 120 phút")+row("08","reading-workshop.html","Luyện đọc ràng buộc","Phân tích despite, unless, select two…")+row("30","atlas.html","Bản đồ quyết định","So sánh các cơ chế thường bị nhầm")+row("05","review.html","Ôn tập nhanh","Tự nhớ lại từng mục tiêu")+row("EN","glossary.html","Từ điển kỹ thuật","Tra tiếng Việt hoặc English")+row("—","saved.html","Bài đã lưu","Tiếp tục những bài cần ôn")+'</div></section><section class="homepart"><div class="label">Cách học</div><h2>Hiểu trước, nhớ sau.</h2>'+vp("Mỗi phiên 10–15 phút: học một bài tiếng Việt, nhìn sơ đồ, tự giải thích, rồi trả lời câu tiếng Anh. Chỉ mở bản dịch nếu cần. Sau đó đọc English để làm quen với cách diễn đạt. Giữ hai mock chưa xem cho hai buổi làm đề độc lập.")+vp("Bản v1.1 tháng 11/2026: 60 câu, 120 phút, 4 trong 6 nhóm tình huống. Đây là tài liệu độc lập, không chứa đề thi thật được tiết lộ. Xem nguồn để biết phạm vi bản dịch và biên tập.","smallnote")+'<p>'+link("sources.html","Nguồn, giấy phép và giới hạn →")+"</p></section>"
setmain("index.html","The Architecture of Claude",hero)

# Source reading collection is an editorial Vietnamese guide with full original English retained.
for m in f.catalog:
    ident=m["id"]
    title,a,c,ids=community[ident]
    path=ident+".html"
    _,_,old=main_parts(path)
    body=vh("Thư viện / "+m["author"],title+".",m["title"],m["license"])
    body+='<p class="source-byline">'+e(m["author"])+' · '+ext(f.origin(m),"Nguồn được ghim phiên bản")+' · '+ext("https://creativecommons.org/licenses/by/4.0/" if m["license"].startswith("CC") else f.UA+"/blob/"+f.UA_REF+"/LICENSE",m["license"])+'</p>'
    body+=vp("Đây là bản đọc tổng hợp và biên tập tiếng Việt, không phải bản dịch đầy đủ từng câu. Nội dung tiếng Anh của tác giả vẫn ở chế độ English; Song ngữ hiển thị cả hai.","smallnote")
    body+=section("01 / Bản đồ kiến thức","Điểm chính của tài liệu.",vp(a)+vp(c))
    for i,objective in enumerate(ids.split(","),1):
        r=virows[objective];en,dev,example=deep[objective]
        body+=section(f"{i+1:02} / {objective}",r[0]+".",vp(r[1])+vp(r[2])+details("Đi sâu kỹ thuật",vp(dev))+'<p class="smallnote">'+link(b.url(objective),"Đọc bài Archread và sơ đồ →")+'</p>')
    body+=section("Đọc tiếp","Tự kiểm tra hiểu biết.",vp("Trước khi chuyển sang bản tiếng Anh, hãy thử giải thích từng quyết định bằng lời của bạn; sau đó đọc ví dụ và self-check của tác giả để phát hiện chỗ chưa hiểu.")+lessonlinks(ids.split(",")))
    body+='<footer class="references"><div class="label">Ghi công và nguồn</div>'+ext(f.origin(m),"Tài liệu gốc · "+m["author"])+'<p>'+link("library.html","Quay lại thư viện")+'</p></footer>'
    setmain(path,title,pair(body,old))
_,_,old=main_parts("library.html")
body=vh("Đọc sâu / Community Library","Một thư viện, một lộ trình.","Không cần đọc lại cùng một kiến thức ở năm nguồn.","14 bản đọc tổng hợp")
body+='<div class="intro">'+vp("Bắt đầu từ bài cốt lõi Archread đã tổng hợp 30 mục tiêu. Khi cần đi sâu, chọn tài liệu theo chủ đề. Tiếng Việt là bản đọc biên tập; English là tài liệu nguồn được cấp phép. Không có bản dịch máy hàng loạt.")+'</div><section><div class="label">01 / Kiến thức thống nhất</div><h2>Năm domain.</h2><div class="chapter-list">'
for i,name in enumerate(domains,1):body+=row(f"{i:02}",f"domain-{i}.html",name,"Cevo / dnacenta · tổng hợp độc lập, không sao chép nguyên văn")
body+='</div></section><section class="homepart"><div class="label">02 / Tài liệu Saqif · CC BY 4.0</div><h2>Tư duy và nguyên lý.</h2><div class="chapter-list">'
for m in f.catalog[:7]:body+=row(m["id"].split("-")[1],m["id"]+".html",community[m["id"]][0],"Bản đọc tiếng Việt + nguyên bản English")
body+='</div></section><section class="homepart"><div class="label">03 / Utkarsh Agarwal · MIT</div><h2>Hướng dẫn theo domain.</h2><div class="chapter-list">'
for m in f.catalog[7:]:body+=row(m["id"].split("-")[1],m["id"]+".html",community[m["id"]][0],"Bản đọc tiếng Việt + nguyên bản English")
body+='</div></section><section class="homepart"><div class="label">04 / Vận dụng</div><h2>Học bằng quyết định.</h2>'+row("06","labs.html","Field labs","Sáu bài thực hành độc lập; aderegil liên kết gốc, không chuyển thể")+row("360","exams.html","Luyện đề và mock","Ngân hàng câu hỏi MIT tích hợp")+'</section>'
setmain("library.html","Thư viện kiến thức",pair(body,old))

# Six production cases and labs in Vietnamese.
for n,r in casevi.items():
    title,scenario,architecture,risk=r
    path=f"case-{n}.html"
    _,_,old=main_parts(path)
    forms=oldforms(old);assert len(forms)==2,path
    body=vh(f"Tình huống {n} / Production systems",title+".",b.cases[int(n)-1][1],"8–12 phút")
    body+=section("Bối cảnh","Bài toán cần giải.",vp(scenario))
    body+=translated_fig(old,"Sơ đồ các bước xử lý trong hệ thống "+title.lower()+".")
    body+=section("Thiết kế","Kiến trúc đề xuất.",vp(architecture))
    body+=section("Điểm cần kiểm tra","Rủi ro và ranh giới.",vp(risk)+lessonlinks(b.cases[int(n)-1][6].split(",")))
    shared='<section class="vi-section"><h2>Hai quyết định cần làm rõ.</h2>'
    for j,form in enumerate(forms,1):
        st,options,ans,why=casequiz[f"case-{n}-{j}"]
        shared+='<div class="recall"><div class="label">Câu '+str(j)+'</div>'+biquiz(form,st,options.split("^"),ans,why.split("^"))+'</div>'
    shared+="</section>"
    setmain(path,title,pair(body,removeforms(old))+shared)
_,_,old=main_parts("practice.html")
body=vh("Thực hành / Production systems","Sáu hệ thống thực tế.","Đọc bối cảnh, xác định ràng buộc, chọn thiết kế.","12 câu hỏi song ngữ")
for n,(title,scenario,arch,risk) in casevi.items():body+=row("0"+n,"case-"+n+".html",title,scenario)
body+=section("Luyện thêm","Đề và bài thực hành.",row("60","exam-1.html","Bộ Foundations song ngữ","Bản dịch và giải thích tiếng Việt theo từng câu")+row("360","exams.html","Các bộ luyện đề","Hai mock 120 phút và bộ nâng cao")+row("06","labs.html","Field labs","Kiểm chứng thiết kế bằng code"))
setmain("practice.html","Sáu hệ thống thực tế",pair(body,old))
_,_,old=main_parts("labs.html")
body=vh("Thực hành / Field labs","Từ kiến thức đến code.","Sáu bài độc lập; dùng fixture cục bộ, không cần API key.","6 bài thực hành")
body+=vp("Các bài dưới đây do Archread biên soạn độc lập. Đề xuất dùng Python hoặc TypeScript và viết test xác định trước khi nối model.")
for n,(title,desc,accept) in labvi.items():
    body+=section("Bài "+n,title+".",vp(desc)+details("Tiêu chí nghiệm thu",vp(accept))+'<p>'+link("case-"+n+".html","Xem tình huống liên quan →")+"</p>")
body+='<footer class="references">'+ext(f.AD,"Lab gốc của aderegil · CC BY-NC-ND 4.0")+'<p class="smallnote">Chỉ liên kết nguồn; không sao chép hoặc chuyển thể mã lab.</p></footer>'
setmain("labs.html","Bài thực hành",pair(body,old))

# Mental models and review use the same study language switch, not additional pages.
modeltitles=["Đơn giản trước","Hướng dẫn và kiểm soát","Tự chủ có ranh giới","Cố định và thích ứng","Cô lập và chia sẻ","Quyền tối thiểu","Cú pháp và ý nghĩa","Precision và recall","Chi phí và độ trễ","Trạng thái và lịch sử","Thất bại và phục hồi","Chứng cứ và độ chắc chắn"]
_,_,old=main_parts("mental.html")
body=vh("Nền tảng / Mental models","Tư duy của architect.","Mười hai góc nhìn để phân biệt những lựa chọn gần giống nhau.","12 nguyên tắc")
for i,(title,txt,vi,related) in enumerate(b.models):
    body+=section("Nguyên tắc "+f"{i+1:02}",modeltitles[i]+".",vp(vi)+lessonlinks(related.split(",")))
setmain("mental.html","Tư duy kiến trúc",pair(body,old))
_,_,old=main_parts("atlas.html")
body=vh("Ôn tập / Decision atlas","Bản đồ quyết định.","Đừng chọn theo từ khóa; hãy nhìn điều kiện thật.","30 đối chiếu")
for d,name in enumerate(domains,1):
    body+='<h2 id="vi-d'+str(d)+'">'+e(name)+'</h2>'
    for ident,r in virows.items():
        if ident.startswith(str(d)+"."):
            body+='<article class="atlas-entry"><div class="label">'+ident+'</div><h3>'+e(r[0])+'</h3>'+vp(r[1])+vp("Khi đổi điều kiện: "+r[3],"smallnote")+link(b.url(ident,True),"Luyện tình huống →","quietlink")+"</article>"
setmain("atlas.html","Bản đồ quyết định",pair(body,old))
_,_,old=main_parts("review.html")
body=vh("Ôn tập / Final revision","Tự nhớ lại 30 nguyên lý.","Tự trả lời trước, mở lời giải sau.","5 domain")
for d,name in enumerate(domains,1):
    body+='<section class="numbered-section" id="vi-d'+str(d)+'"><div class="label">Domain '+str(d)+' · '+str(b.D[d-1][1])+'%</div><h2>'+e(name)+'</h2>'
    for ident,r in virows.items():
        if ident.startswith(str(d)+"."):
            body+=details(ident+" · "+r[4],vp(r[5])+link(b.url(ident),"Đọc lại "+r[0]+" →"))
    body+="</section>"
body+=vp("Làm hai đề mock chưa xem sau khi đã tự giải thích được các nguyên lý. Điểm thô không quy đổi trực tiếp sang scaled score chính thức.","smallnote")
setmain("review.html","Ôn tập nhanh",pair(body,old))

# Exam content stays English-first by design. Only authored translations are labelled translations.
# Build a contextual vocabulary list from verified, local glossary entries for all 360 questions.
glossary=[]
g=read("glossary.html")
for m in re.finditer(r'<div class="glossary-entry"><div><b>(.*?)</b><span lang="vi">(.*?)</span></div>',g,re.S):
    term,meaning=html.unescape(m[1]),html.unescape(m[2])
    if len(term)>=4 and "/" not in term:
        glossary.append((term,meaning))
glossary.sort(key=lambda x:(-len(x[0]),x[0].casefold()))
def hints(text):
    out=[]
    for term,meaning in glossary:
        if re.search(r"(?<![\w])"+re.escape(term)+r"(?![\w])",text,re.I):
            out.append({"term":term,"meaning":meaning})
        if len(out)>=8:break
    return out
for n in range(1,7):
    path=f"exam-{n}.html"
    s=read(path)
    match=re.search(r'(<script id="exam-data" type="application/json">)(.*?)(</script>)',s,re.S)
    assert match,path
    data=json.loads(match[2])
    for q in data["questions"]:
        q["vocabulary"]=hints(q["stem"]+" "+" ".join(q["options"]))
        if n==1:
            ans,st,op,why=examvi[q["number"]]
            assert sorted(ans.split(","))==sorted(q["answer"]),(n,q["number"])
            q["vi"]={"stem":st,"options":op.split("^"),"rationale":why}
        # Optional, explicitly keyed post-submission explanations in other sets.
        review_file=C/f"vi-exam-{n}-review.txt"
        if n!=1 and review_file.exists():
            reviews={int(a):[ans,why] for a,ans,why in b.load(review_file.name,3)}
            if q["number"] in reviews:
                ans,why=reviews[q["number"]]
                assert sorted(ans.split(","))==sorted(q["answer"])
                q["vi_review"]=why
    data["domains_vi"]=domains
    payload=f.inert_json(data)
    s=s[:match.start(2)]+payload+s[match.end(2):]
    # Intro guidance outside the exam app does not reveal answers.
    note=vp("Bộ Foundations: đọc câu hỏi English, mở dịch câu hỏi và lựa chọn nếu cần. Lời giải tiếng Việt chỉ xuất hiện sau khi kiểm tra đáp án." if n==1 else "Chế độ thi thử: không hiển thị hỗ trợ ngôn ngữ khi đang làm bài. Sau khi nộp có thể xem từ vựng và bài liên quan." if n in (2,3) else "Bộ nâng cao giữ nguyên câu hỏi English; hỗ trợ từ vựng theo câu và liên kết bài tiếng Việt. Không gọi dịch tự động qua mạng.","smallnote")
    s=s.replace('<div id="exam-app"',note+'<div id="exam-app"',1)
    write(path,s)
_,_,old=main_parts("exams.html")
body=vh("Luyện đề / Practice library","Luyện đọc và suy luận.","402 câu hỏi toàn sách · 360 câu cộng đồng · 2 mock.","Tiếng Anh của kỳ thi")
body+=vp("Bộ 1 có 60 câu đã biên tập bản dịch câu hỏi và lựa chọn, cùng lời giải tiếng Việt. 42 câu Archread trong các bài vận dụng và case cũng có bản dịch. Các bộ nâng cao còn lại giữ English, hỗ trợ từ vựng và bài liên quan; không giả định đã có bản dịch đầy đủ.")
body+=section("01 / Luyện có hỗ trợ","Foundations.",row("60","exam-1.html","Luyện đề song ngữ","Mở bản dịch khi cần · kiểm tra từng câu")+row("42","practice.html","Bài tập Archread","30 câu vận dụng + 12 câu case study"))
body+=section("02 / Nâng cao","Hard practice.",''.join(row(str(n),f"exam-{n}.html","Bộ nâng cao "+str(n),"60 câu · English + từ vựng") for n in (4,5,6)))
body+=section("03 / Thi thử","Hai buổi thi độc lập.",row("A","exam-2.html","Mock A","60 câu · 120 phút · 4 scenario")+row("B","exam-3.html","Mock B","60 câu · 120 phút · 4 scenario"))
body+=vp("Câu hỏi cộng đồng được tác giả Utkarsh Agarwal công bố là câu luyện tập tự soạn, MIT. Điểm tại đây là điểm thô, không phải kết quả chính thức.","smallnote")
setmain("exams.html","Luyện đề và thi thử",pair(body,old),False)

# Localize book navigation, labels and targeted reference pages.
simple_titles={
"english.html":("Tiếng Anh chuyên ngành","Học các cụm từ chỉ mục tiêu, điều kiện và sự đánh đổi. Câu ví dụ vẫn là tiếng Anh để luyện đọc."),
"reading-workshop.html":("Luyện đọc câu hỏi","Đọc kỹ ràng buộc trước khi chọn đáp án. Mỗi ví dụ có phân tích tiếng Việt trong phần mở rộng."),
"glossary.html":("Từ điển EN–VI","Tra cứu từ khóa tiếng Anh hoặc tiếng Việt không dấu; bấm vào mã bài để đọc trong ngữ cảnh."),
"search.html":("Tìm kiến thức","Tìm bằng tiếng Việt có dấu hoặc không dấu, hoặc thuật ngữ tiếng Anh."),
"saved.html":("Bài đã lưu","Bookmark và vị trí đọc được lưu trên trình duyệt này."),
"sources.html":("Nguồn và biên tập","Nguồn gốc, giấy phép, giới hạn bản dịch và phiên bản kiến thức.")}
for path,(title,dek) in simple_titles.items():
    _,_,old=main_parts(path)
    newheader=vh("Archread / Tham chiếu",title+".",dek,"EN–VI")
    old=re.sub(r'<header>.*?</header>',newheader,old,count=1,flags=re.S)
    if path=="sources.html":
        old=newheader+'<div class="intro">'+vp("Archread là sổ tay độc lập, không phải tài liệu chính thức của Anthropic. Phần học chính gồm 30 bài nguyên lý, 30 bài vận dụng và phần đọc sâu tiếng Việt. 14 tài liệu cộng đồng có bản đọc tổng hợp tiếng Việt, không phải bản dịch toàn văn. 42 câu hỏi gốc và 60 câu Foundations có bản dịch câu hỏi/lựa chọn. Các bộ khác giữ tiếng Anh, có hỗ trợ từ vựng. Hai mock không hiển thị bản dịch hoặc từ vựng trong lúc làm.")+'</div>'+old[old.index("<h2>Official references."): ] if "<h2>Official references." in old else old
        old=old.replace("Community reading.","Thư viện cộng đồng.").replace("Official references.","Tài liệu chính thức.").replace("Version boundaries.","Lưu ý phiên bản.").replace("Typography &amp; privacy.","Typography và quyền riêng tư.")
    setmain(path,title,old)

# Reuse the original links and hrefs. Translate only navigation chrome and chapter link titles.
titles={**navtitles,**{f"domain-{i}.html":name for i,name in enumerate(domains,1)}}
for ident,r in virows.items():titles[b.url(ident)]=ident+" · "+r[0];titles[b.url(ident,True)]=ident+" · Vận dụng"
for n,r in casevi.items():titles[f"case-{n}.html"]=r[0]
for ident,r in community.items():titles[ident+".html"]=r[0]
for path in sorted(S.glob("*.html")):
    s=read(path.name)
    def localnav(m):
        block=m[0]
        def item(a):
            href=a[1]
            return a[0].replace(a[2],e(titles[href]),1) if href in titles else a[0]
        return re.sub(r'<a href="([^"]+)"[^>]*>([^<]+)</a>',item,block)
    s=re.sub(r'<nav aria-label="(?:Book navigation|Section navigation)">.*?</nav>',localnav,s,flags=re.S)
    s=s.replace('<html lang="en">','<html lang="vi">',1)
    for a,c in [
        ('Skip to content','Đến nội dung'),('>Search</span>','>Tìm</span>'),('>Contents</span>','>Mục lục</span>'),('>Reading settings</div>','>Cài đặt đọc</div>'),('>Text size</span>','>Cỡ chữ</span>'),('>Theme</span>','>Giao diện</span>'),('>Paper</button>','>Giấy</button>'),('>Dark</button>','>Tối</button>'),('>Reading aids</span>','>Hỗ trợ đọc</span>'),('>Save book offline</button>','>Lưu sách offline</button>'),('>The handbook</div>','>Mục lục sách</div>'),(">The reader's edition</div>",">Vietnamese Reader</div>"),('English first. Vietnamese when needed.','Hiểu bằng tiếng Việt. Suy luận bằng tiếng Anh.'),('Editorial notes &amp; sources ↗','Nguồn và biên tập ↗'),('Archread · Independent study edition','Archread · Vietnamese Reader'),('>Contents ↑</a>','>Mục lục ↑</a>'),('assets/full.css?v=2','assets/full.css?v=3'),('assets/reader.js?v=2','assets/reader.js?v=3'),('assets/search-index.js?v=2','assets/search-index.js?v=3'),('src="assets/exam.js"','src="assets/exam.js?v=3"')]:
        s=s.replace(a,c)
    s=s.replace("</head>",'<link rel="stylesheet" href="assets/vi.css?v=3"><script src="assets/reader-vi.js?v=3" defer></script></head>',1)
    write(path.name,s)
# Prefer Vietnamese result titles while keeping the searchable English text. Preserve exam-answer exclusion.
(S/"assets/search-index.js").write_text("window.ARCHREAD_INDEX="+f.inert_json(b.index)+";\n",encoding="utf-8")
# Versioned offline manifest includes every generated page and both new assets.
sw=read("sw.js")
oldlist=json.loads(re.search(r"const FILES=(\[.*?\]);",sw)[1])
assets=["./"+str(x.relative_to(S)) for x in sorted((S/"assets").glob("*")) if x.is_file()]
files=sorted(set(["./"+x.name for x in S.glob("*.html")]+assets+["./manifest.webmanifest","./assets/reader.js?v=3","./assets/search-index.js?v=3","./assets/full.css?v=3","./assets/vi.css?v=3","./assets/reader-vi.js?v=3","./assets/exam.js?v=3"]))
version=hashlib.sha256("".join(hashlib.sha256((S/urlsplit(x[2:]).path).read_bytes()).hexdigest() for x in files).encode()).hexdigest()[:12]
sw=re.sub(r'const CACHE="[^"]+";const FILES=\[.*?\];','const CACHE="archread-vi-'+version+'";const FILES='+json.dumps(files)+';',sw,count=1)
write("sw.js",sw)
summary=json.loads(read("edition.json"))
summary.update(edition="vietnamese-reader",vietnamese_core=30,vietnamese_applied=30,vietnamese_cases=6,vietnamese_community_syntheses=14,vietnamese_labs=6,bilingual_questions=102,community_translation_sets=[1],vietnamese_translation_scope="42 original questions and 60 community questions; 14 editorial reading syntheses, not full source translations")
write("edition.json",json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
print(json.dumps(summary,ensure_ascii=False))
