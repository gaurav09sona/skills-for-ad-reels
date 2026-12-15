"""Create an independent Remotion project from a Markdown knowledge script."""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
PROJECT_SCRIPTS = ('audio.py', 'sfx_designs.py', 'mix_effects.py')


def draft(markdown: str, fallback: str) -> dict:
    front = re.match(r'^---\s*\n(.*?)\n---(?:\n|$)', markdown, re.S)
    body = markdown[front.end():] if front else markdown
    meta_title = re.search(r'^title:\s*(.+)$', front.group(1), re.M) if front else None
    lines = body.splitlines()
    title = next(
        (line[2:].strip() for line in lines if line.startswith('# ')),
        meta_title.group(1).strip().strip('\'"') if meta_title else fallback,
    )
    chapters = []
    fence = None
    beat_id = 0
    for line in lines:
        text = line.strip()
        if text.startswith(('```', '~~~')):
            fence = None if fence and text.startswith(fence) else text[:3]
            continue
        if fence or not text or text.startswith(('!', '|', '<', '---')):
            continue
        if text.startswith('## '):
            chapters.append({'title': text[3:].strip(), 'beats': []})
            continue
        if text.startswith('#'):
            continue
        text = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', text)
        text = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', text)
        text = re.sub(r'^([-*+] |\d+\. |> )', '', text).replace('**', '').replace('`', '')
        if not text.strip():
            continue
        if not chapters:
            chapters.append({'title': '开场', 'beats': []})
        for sentence in re.findall(r'[^。！？]+[。！？]?', text.strip()):
            cleaned = sentence.strip()
            if not cleaned:
                continue
            beat_id += 1
            chapters[-1]['beats'].append({
                'id': beat_id,
                'text': cleaned,
                'label': chapters[-1]['title'],
                'items': [],
                'frames': 90,
            })
    chapters = [ch for ch in chapters if ch['beats']]
    if not chapters:
        raise ValueError('稿件缺少可预览的正文。')
    cursor = 0
    for ch in chapters:
        for beat in ch['beats']:
            beat['startFrame'] = cursor
            cursor += beat['frames']
            beat['endFrame'] = cursor
    return {'title': title, 'fps': 30, 'chapters': chapters}


def initialize(source: Path, dest: Path) -> None:
    source, dest = Path(source).resolve(), Path(dest).resolve()
    if not source.is_file():
        raise FileNotFoundError(f'找不到稿件文件：{source}')
    if dest.exists():
        raise ValueError(f'输出目录已存在：{dest}')
    original = source.read_text(encoding='utf-8')
    demo = source == (ROOT / 'examples/prefix-cache.md').resolve()
    plan = None if demo else draft(original, source.stem)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        project = Path(tmp) / 'video'
        shutil.copytree(
            ROOT / 'assets/starter',
            project,
            ignore=shutil.ignore_patterns('node_modules', '.DS_Store', 'out', 'output', 'build'),
        )
        shutil.copy2(source, project / 'source.md')
        (project / 'public/audio').mkdir(parents=True, exist_ok=True)
        (project / 'public/images').mkdir(parents=True, exist_ok=True)
        if plan:
            (project / 'src/film.json').write_text(
                json.dumps(plan, ensure_ascii=False, indent=2) + '\n',
                encoding='utf-8',
            )
        for name in PROJECT_SCRIPTS:
            shutil.copy2(ROOT / 'scripts' / name, project / name)
        project.rename(dest)
    print(dest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Markdown 稿件路径')
    parser.add_argument('output', type=Path, help='新建视频工程目录')
    args = parser.parse_args()
    initialize(args.source, args.output)
