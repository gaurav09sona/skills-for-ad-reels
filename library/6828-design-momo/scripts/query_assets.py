"""Find packaged assets and provenance by page, role or selector; no network."""
import argparse,json,pathlib,unicodedata

def normalized(s):
 return ''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('đ','d')) if unicodedata.category(c)!='Mn')
def main():
 p=argparse.ArgumentParser();p.add_argument('query',nargs='?',default='');p.add_argument('--limit',type=int,default=8);a=p.parse_args();root=pathlib.Path(__file__).resolve().parents[1];rows=json.loads((root/'assets/asset-manifest.json').read_text(encoding='utf-8'));words=normalized(a.query).split();matches=[]
 for row in rows:
  text=normalized(json.dumps(row,ensure_ascii=False))
  if all(w in text for w in words):matches.append(row)
 print(json.dumps({'total_matches':len(matches),'assets':matches[:max(1,a.limit)]},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
