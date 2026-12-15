"""Verify provenance hashes, font subsets and local skill references; no network."""
import argparse,hashlib,json,pathlib,re,sys

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=pathlib.Path,default=pathlib.Path(__file__).resolve().parents[1]);args=ap.parse_args();root=args.root.resolve();errors=[]
 manifest=json.loads((root/'assets/asset-manifest.json').read_text(encoding='utf-8'))
 for row in manifest:
  dest=(root/row['local_path']).resolve()
  if not dest.is_relative_to(root):errors.append('Asset path escapes skill: '+row['local_path']);continue
  if not dest.is_file():errors.append('Missing asset: '+row['local_path']);continue
  if hashlib.sha256(dest.read_bytes()).hexdigest()!=row['sha256']:errors.append('Hash mismatch: '+row['local_path'])
 fonts=list((root/'assets/fonts').glob('*.woff2'))
 if len(fonts)!=9:errors.append('Expected 3 families x 3 subsets; got '+str(len(fonts)))
 for f in fonts:
  if f.read_bytes()[:4]!=b'wOF2':errors.append('Invalid WOFF2 magic: '+f.name)
 for f in root.rglob('*.md'):
  for link in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf-8')):
   if '://' in link or link.startswith(('#','mailto:')):continue
   target=link.split('#')[0]
   if not (f.parent/target).exists():errors.append('Broken markdown link: '+str(f.relative_to(root))+' -> '+target)
 for f in (root/'assets').glob('*.css'):
  for link in re.findall(r'url\([\"\']?([^\"\')]+)',f.read_text(encoding='utf-8')):
   if link.startswith(('data:','http:','https:','#')):continue
   if not (f.parent/link).is_file():errors.append('Broken CSS resource: '+link)
 entry=(root/'SKILL.md').read_text(encoding='utf-8')
 if not entry.startswith('---\n'):errors.append('Missing frontmatter')
 if len(entry.splitlines())>=500:errors.append('Entrypoint exceeds 499 lines')
 print(json.dumps({'ok':not errors,'manifest_assets':len(manifest),'font_files':len(fonts),'markdown_files':len(list(root.rglob('*.md'))),'errors':errors},ensure_ascii=False,indent=2))
 return 1 if errors else 0
if __name__=='__main__':sys.exit(main())
