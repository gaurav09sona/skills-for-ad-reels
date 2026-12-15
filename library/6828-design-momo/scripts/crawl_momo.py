import argparse, collections, concurrent.futures, hashlib, html, json, pathlib, re, threading, time, urllib.error, urllib.parse, urllib.request, urllib.robotparser, xml.etree.ElementTree as ET
from html.parser import HTMLParser
BASE='https://www.momo.vn/'
UA='MoMoDesignResearch/1.0 (+public design documentation; low concurrency)'
class Parser(HTMLParser):
 def __init__(self):
  super().__init__(); self.title=''; self.headings=[]; self.css=[]; self.js=[]; self.images=[]; self.media=[]; self.links=[]; self.inline=[]; self.text=[]; self.stack=[]; self.current=None
 def handle_starttag(self,tag,attrs):
  a=dict(attrs); self.stack.append(tag)
  if tag in ('title','h1','h2','h3'): self.current=[tag,[]]
  if tag=='link' and ('stylesheet' in a.get('rel','') or '.css' in a.get('href','')): self.css.append(a.get('href',''))
  if tag=='script' and a.get('src'): self.js.append(a['src'])
  if tag=='img': self.images.append({k:a[k] for k in ('src','data-src','alt','width','height','srcset') if k in a})
  if tag in ('video','source','lottie-player','dotlottie-player'): self.media.append({'tag':tag,**a})
  if tag=='a' and a.get('href'): self.links.append(a['href'])
  if tag=='style': self.inline.append('')
 def handle_data(self,data):
  if self.current: self.current[1].append(data)
  if self.stack and self.stack[-1]=='style' and self.inline: self.inline[-1]+=data
  if self.stack and self.stack[-1] not in ('script','style','noscript'): self.text.append(data)
 def handle_endtag(self,tag):
  if self.current and self.current[0]==tag:
   text=' '.join(''.join(self.current[1]).split())
   if tag=='title' and not self.title: self.title=text
   elif text: self.headings.append({'level':tag,'text':text})
   self.current=None
  if tag in self.stack:
   i=len(self.stack)-1-self.stack[::-1].index(tag); self.stack=self.stack[:i]
def get(url):
 req=urllib.request.Request(url,headers={'User-Agent':UA,'Accept':'text/html,application/xml,text/css,*/*'})
 start=time.monotonic()
 with urllib.request.urlopen(req,timeout=8) as r:
  chunks=[];total=0
  while True:
   if time.monotonic()-start>16: raise TimeoutError('Total response deadline exceeded (16 seconds)')
   part=r.read1(131072)
   if not part:break
   total+=len(part)
   if total>14000000:raise ValueError('Response exceeds 14MB research budget')
   chunks.append(part)
  return r.status,r.url,r.headers.get('Content-Type',''),b''.join(chunks)
def norm(url):
 p=urllib.parse.urlsplit(html.unescape(url)); return urllib.parse.urlunsplit((p.scheme,p.netloc,p.path or '/',p.query,''))
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--out',default='work/momo-research'); ap.add_argument('--discover-only',action='store_true'); ap.add_argument('--max-pages',type=int,default=0); ap.add_argument('--workers',type=int,default=4); ap.add_argument('--max-network-errors',type=int,default=40); args=ap.parse_args(); out=pathlib.Path(args.out); out.mkdir(parents=True,exist_ok=True); (out/'html').mkdir(exist_ok=True); (out/'assets').mkdir(exist_ok=True)
 robot_text=get(BASE+'robots.txt')[3].decode('utf-8','replace'); (out/'robots.txt').write_text(robot_text,encoding='utf-8'); rp=urllib.robotparser.RobotFileParser(); rp.parse(robot_text.splitlines())
 maps=[BASE+'sitemap.xml']+re.findall(r'^Sitemap:\s*(\S+)',robot_text,re.M|re.I); seen=set(); urls=set(); maplog=[]
 while maps:
  url=maps.pop(0)
  if url in seen: continue
  seen.add(url)
  try:
   status,final,ctype,data=get(url); root=ET.fromstring(data); locs=[x.text.strip() for x in root.iter() if x.tag.endswith('loc') and x.text]; index=root.tag.endswith('sitemapindex'); (out/('sitemap-'+hashlib.sha256(url.encode()).hexdigest()[:12]+'.xml')).write_bytes(data)
   maplog.append({'url':url,'status':status,'entries':len(locs),'index':index})
   if index: maps.extend(x for x in locs if urllib.parse.urlsplit(x).hostname in ('momo.vn','www.momo.vn'))
   else: urls.update(norm(x) for x in locs if urllib.parse.urlsplit(x).hostname in ('momo.vn','www.momo.vn'))
  except Exception as e: maplog.append({'url':url,'error':str(e)})
  print(json.dumps(maplog[-1],ensure_ascii=False),flush=True)
 home=(out/'home.html').read_text(encoding='utf-8') if (out/'home.html').exists() else ''
 hp=Parser(); hp.feed(home)
 urls.add(BASE)
 for href in hp.links:
  u=norm(urllib.parse.urljoin(BASE,href)); p=urllib.parse.urlsplit(u)
  if p.hostname in ('momo.vn','www.momo.vn') and not p.query: urls.add(u)
 ordered=sorted(urls,key=lambda u:(len(urllib.parse.urlsplit(u).path.split('/')),u))
 discover={'captured_at':'2026-12-04','base':BASE,'sitemaps':maplog,'url_count':len(ordered),'groups':dict(collections.Counter(urllib.parse.urlsplit(u).path.strip('/').split('/')[0] or '/' for u in ordered)),'urls':ordered}
 (out/'discovery.json').write_text(json.dumps(discover,ensure_ascii=False,indent=2),encoding='utf-8'); print('DISCOVERY '+str(len(ordered)),flush=True)
 if args.discover_only: return
 queue=ordered[:args.max_pages] if args.max_pages else ordered
 dest=out/'pages.jsonl'; completed=set()
 if dest.exists():
  for line in dest.read_text(encoding='utf-8').splitlines():
   try: row=json.loads(line); completed.add(row['url'])
   except Exception: pass
 todo=[u for u in queue if u not in completed]; lock=threading.Lock(); started=time.time()
 stopped=threading.Event()
 def crawl(url):
  if stopped.is_set():return {'url':url,'status':'not-attempted'}
  key=hashlib.sha256(url.encode()).hexdigest()[:20]
  if not rp.can_fetch(UA,url): return {'url':url,'status':'robots-disallowed','key':key}
  try:
   status,final,ctype,data=get(url); text=data.decode('utf-8','replace'); p=Parser(); p.feed(text)
   # Store source for reusable landing pages; retain semantic extraction for every fetched page.
   path=urllib.parse.urlsplit(url).path
   deep=not re.search(r'^/(blog|tin-tuc|hoi-dap|huong-dan)/[^/]+',path)
   if deep: (out/'html'/(key+'.html')).write_bytes(data)
   visible=' '.join(' '.join(p.text).split())
   row={'url':url,'final_url':final,'status':status,'key':key,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'title':p.title,'headings':p.headings,'css':sorted(set(urllib.parse.urljoin(final,x) for x in p.css)),'js':sorted(set(urllib.parse.urljoin(final,x) for x in p.js)),'images':p.images,'media':p.media,'fonts':sorted(set(re.findall(r'https?[^\s\"<>]+\.(?:woff2?|ttf)',text))),'inline_css':'\n'.join(p.inline),'text_excerpt':visible[:1600],'text_chars':len(visible),'text_sha256':hashlib.sha256(visible.encode()).hexdigest(),'class_signals':sorted(set(re.findall(r'\b(?:gsap|ScrollTrigger|lottie|swiper|aos|parallax|bounce|sticky|animate|motion)[\w-]*',text,re.I)))[:100]}
   return row
  except urllib.error.HTTPError as e: return {'url':url,'status':e.code,'error':str(e),'key':key}
  except Exception as e: return {'url':url,'status':'error','error':str(e),'key':key}
 n=0; counts=collections.Counter()
 with dest.open('a',encoding='utf-8') as f, concurrent.futures.ThreadPoolExecutor(max_workers=min(8,max(1,args.workers))) as pool:
  futures=[pool.submit(crawl,u) for u in todo]
  for future in concurrent.futures.as_completed(futures):
   row=future.result()
   if row['status']=='not-attempted':continue
   if row['status']=='error' and counts['error']+1>=args.max_network_errors:stopped.set()
   f.write(json.dumps(row,ensure_ascii=False)+'\n'); f.flush(); n+=1; counts[str(row['status'])]+=1
   if n%40==0: print(json.dumps({'done':n,'remaining':len(todo)-n,'seconds':round(time.time()-started),'status':dict(counts)}),flush=True)
 print(json.dumps({'complete':n,'status':dict(counts),'seconds':round(time.time()-started),'stopped_after_network_errors':stopped.is_set(),'unattempted':len(todo)-n}),flush=True)
if __name__=='__main__': main()