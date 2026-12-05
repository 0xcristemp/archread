from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import re, json
root=Path(__file__).resolve().parents[1]/'site'
class Parse(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.ids=[];self.questions=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if 'data-qid' in a:self.questions.append(a['data-qid'])
  for k in ['href','src']:
   if k in a:self.links.append(a[k])
pages={}
for f in root.glob('*.html'):
 p=Parse();p.feed(f.read_text());pages[f.name]=p
errors=[];q=[];link_count=0
for f,p in pages.items():
 if len(set(p.ids))!=len(p.ids):errors.append(f+' duplicate id')
 q.extend(p.questions)
 for href in p.links:
  u=urlsplit(href)
  if u.scheme or u.netloc:continue
  link_count+=1
  path=unquote(u.path) or f
  if not (root/path).exists():errors.append(f+' missing '+path)
  if u.fragment and path in pages and u.fragment not in pages[path].ids:errors.append(f+' missing anchor '+href)
assert len(q)==len(set(q))==42,(len(q),len(set(q)))
assert len(pages)==81,len(pages)
assert not errors,errors
print(json.dumps({'pages':len(pages),'local_links_checked':link_count,'selectable_questions':len(q),'duplicate_or_broken_links':len(errors)}))
