"""Search the packaged page index without loading the full catalog into context."""
import argparse,json,pathlib,unicodedata
def simplify(text):
 return ''.join(c for c in unicodedata.normalize('NFD',text.lower().replace('đ','d')) if unicodedata.category(c)!='Mn')
def main():
 p=argparse.ArgumentParser();p.add_argument('query',nargs='?',default='');p.add_argument('--limit',type=int,default=15);p.add_argument('--status');args=p.parse_args()
 root=pathlib.Path(__file__).resolve().parents[1];data=json.loads((root/'references/page-index.json').read_text(encoding='utf-8'));rows=data.get('pages',data) if isinstance(data,dict) else data
 words=simplify(args.query).split();matches=[]
 for row in rows:
  if args.status and str(row.get('status'))!=args.status:continue
  text=simplify(row.get('url','')+' '+row.get('title','')+' '+' '.join(row.get('headings',[])))
  if all(word in text for word in words):matches.append(row)
 print(json.dumps({'total_matches':len(matches),'results':matches[:max(1,args.limit)]},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
