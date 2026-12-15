"""Turn the time-train-2026 v1.0.0 release into an editable local ADu Director project."""
import argparse
import datetime
import hashlib
import html
import json
import re
import uuid
import wave
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

EXPECTED = '91a173e6e75157e13d7cf4b4bde27da93d64dc2c2cab8a30d1e31b19a0d85a4a'


def assemble(template, source, output):
    if not source.is_dir() or output.suffix != '.motion':
        raise ValueError('需要素材目录，且输出文件以 .motion 结尾')
    if hashlib.sha256(template.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError('请使用 time-train-2026 v1.0.0 官方发布包，校验值不符')
    with ZipFile(template) as package:
        specs = json.loads(package.read('params.schema.json'))['properties']
        settings = source / 'copy.json'
        edits = json.loads(settings.read_text(encoding='utf-8-sig')) if settings.is_file() else {}
        if not isinstance(edits, dict):
            raise ValueError('copy.json 应为 JSON 对象')
        replacements = {}
        for key, value in edits.items():
            if not key.startswith('text') or key not in specs:
                raise ValueError('无效文字字段 ' + key)
            if not isinstance(value, str) or not value.strip() or len(value) > specs[key]['maxLength'] or any(ord(c) < 32 for c in value):
                raise ValueError('文字为空、包含控制字符或过长 ' + key)
            if key == 'text24' and len(value.split('|')) != 43:
                raise ValueError('text24 应有 43 个分句，以半角竖线分隔')
            replacements[specs[key]['x-adudir-replace']['at']] = value
        page = package.read('src/index.html').decode()
        comp = package.read('src/composition.html').decode()
        match = re.search(r"overrides='([^']*)'", comp)
        slots = json.loads(html.unescape(match[1]))
        for slot in slots:
            if slot['at'] in replacements:
                slot['text'] = replacements[slot['at']]
                pattern = r'(<span id="' + re.escape(slot['at'][1:]) + r'">).*?(</span>)'
                page = re.sub(pattern, lambda m: m[1] + html.escape(slot['text']) + m[2], page)
        data = json.dumps(slots, ensure_ascii=False).replace('&', '&amp;').replace("'", '&#39;').replace('<', '&lt;')
        comp = comp[:match.start(1)] + data + comp[match.end(1):]
        voice = source / 'voice.wav'
        if voice.is_file():
            with wave.open(str(voice), 'rb') as reader:
                if abs(reader.getnframes() / reader.getframerate() - 88.5) > .02:
                    raise ValueError('voice.wav 应为 88.5 秒 PCM WAV')
        else:
            comp = re.sub(r'<section><audio id="narration".*?</section>', '', comp)
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        meta = dict(format='adudir-motion-project', specVersion='2.0.0',
                    packageProfile='adudir-motion-project/2',
                    project=dict(id=str(uuid.uuid4()), name='我的时光列车', createdAt=now,
                                 updatedAt=now, revision=1, origin=dict(made='template', at=now)),
                    runtime=dict(profile='adudir.composition/1', entry='composition.html', engine='adudir-motion-studio'))
        missing = []
        with ZipFile(output, 'x', compression=ZIP_DEFLATED, compresslevel=2) as project:
            project.writestr('motion.json', json.dumps(meta, ensure_ascii=False))
            project.writestr('composition.html', comp)
            project.writestr('index.html', page)
            if voice.is_file():
                project.write(voice, 'voice/talk.wav')
            for path in package.namelist():
                if not path.startswith('src/') or path[4:] in ('composition.html', 'index.html', 'needs-update.html'):
                    continue
                target = path[4:]
                if target.startswith('media/'):
                    item = source / Path(target).name[1:]
                    if item.is_file():
                        project.write(item, target)
                        continue
                    missing.append(item.name)
                project.writestr(target, package.read(path))
            project.writestr('licenses/TEMPLATE-LICENSE.txt', package.read('licenses/TEMPLATE-LICENSE.txt'))
    print('已创建本地工程', output)
    if missing:
        print('以下素材仍用月历示例', ', '.join(sorted(missing)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('template', type=Path)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    assemble(args.template, args.source, args.output)
