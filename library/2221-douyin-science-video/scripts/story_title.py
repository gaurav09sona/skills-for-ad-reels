"""One confirmed editorial title; deterministic, independent video header.

Call prepare only AFTER the user's title confirmation. This module never selects
a title or generates publishing artwork. Existing manifests without both title
fields retain their original behavior.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import unicodedata

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

LEGACY_STYLE = dict(fontFamily='Wawati SC', fontSize=72, fill='#B34A42',
             strokeWidth=0, background=None, shadow='none', center=[540,126],
             safeRect=[80,32,920,188], lineGapPx=12, startFrame=0)
TITLE_SAFE_RECT = (80, 32, 920, 144)
TITLE_BOTTOM_INSET_PX = 4
CONTENT_TOP_BOUNDARY = 196
MIN_FONT_SIZE = 44
MAX_FONT_SIZE = 72


def confirmed_title(manifest):
    data = manifest.get('confirmedTitle')
    if not isinstance(data, dict) or not isinstance(data.get('text'), str):
        raise ValueError('需要用户确认后的 confirmedTitle.text，不能自动选择标题')
    text = data['text']
    if not text or text != text.strip() or any(unicodedata.category(c).startswith('C') for c in text):
        raise ValueError('统一标题须非空，无首尾空白、换行或隐藏控制字符')
    han = sum(unicodedata.name(c, '').startswith(('CJK UNIFIED IDEOGRAPH', 'CJK COMPATIBILITY IDEOGRAPH')) for c in text)
    if han > 20:
        raise ValueError('统一标题不能超过20个汉字')
    return text


def _validate_font(path, text):
    path = Path(path)
    with TTFont(path) as data:
        names = {n.toUnicode() for n in data['name'].names if n.nameID == 6}
        if 'DFWaWaSC-W5' not in names:
            raise ValueError('顶部标题须使用真实Wawati SC / DFWaWaSC-W5')
        cmap = data.getBestCmap()
        missing = [c for c in text if not c.isspace() and ord(c) not in cmap]
        if missing:
            raise ValueError('标题字体缺字：' + ''.join(dict.fromkeys(missing)))


def _line_pixels(text, font):
    bbox = font.getbbox(text)
    image = Image.new('RGBA', (max(1,bbox[2]-bbox[0])+8,max(1,bbox[3]-bbox[1])+8))
    ImageDraw.Draw(image).text((4-bbox[0],4-bbox[1]), text, font=font, fill=LEGACY_STYLE['fill'])
    actual = image.getchannel('A').getbbox()
    if actual is None:
        raise ValueError('标题行没有可见字形')
    return image.crop(actual)


def fit_single_line_title(text, font_file):
    """Measure the confirmed text or a candidate with the actual Wawati SC glyphs."""
    _validate_font(font_file, text)
    _, _, width, height = TITLE_SAFE_RECT
    for size in range(MAX_FONT_SIZE, MIN_FONT_SIZE - 1, -1):
        glyph = _line_pixels(text, ImageFont.truetype(str(font_file), size))
        if glyph.width <= width and glyph.height <= height - TITLE_BOTTOM_INSET_PX:
            return size, glyph
    raise ValueError(f'顶部标题在 {MIN_FONT_SIZE}px 仍无法单行容纳，请缩短候选并请用户确认')


def prepare_header_title(manifest, root, lines=None, layer_file='assets/title/header.png', *, layout_version=2):
    """Return config and RGBA pixels without writing any production file."""
    root = Path(root)
    text = confirmed_title(manifest)
    if manifest.get('canvas',{}).get('width',1080) != 1080 or manifest.get('canvas',{}).get('height',1920) != 1920:
        raise ValueError('当前顶部标题版式要求1080×1920')
    ctas = [p for p in manifest.get('comicPanels',[]) if p.get('staticKind') == 'fixed-cta']
    if len(ctas) != 1 or type(ctas[0].get('startFrame')) is not int or ctas[0]['startFrame'] <= 0:
        raise ValueError('顶部标题需要唯一CTA起始帧')
    if not isinstance(layer_file,str) or Path(layer_file).is_absolute() or '..' in Path(layer_file).parts:
        raise ValueError('顶部标题运行图须位于当前故事相对目录')
    font_file = Path(manifest['annotationFontFile'])
    if not font_file.is_absolute():font_file=root/font_file
    if layout_version == 1:
        return _prepare_legacy_title(text, font_file, lines, layer_file, ctas[0]['startFrame'])
    if layout_version != 2:
        raise ValueError('未知的顶部标题布局版本')
    if lines is not None and lines != [text]:
        raise ValueError('新顶部标题只允许单行，须与确认原文逐字一致')

    font_size, glyph = fit_single_line_title(text, font_file)
    safe_x, safe_y, safe_width, safe_height = TITLE_SAFE_RECT
    bottom = safe_y + safe_height - TITLE_BOTTOM_INSET_PX
    left = round(safe_x + (safe_width - glyph.width) / 2)
    top = bottom - glyph.height
    rect = [left, top, glyph.width, glyph.height]
    image = Image.new('RGBA', (1080, 1920))
    image.alpha_composite(glyph, (left, top))
    config = {
        'layoutVersion': 2,
        'fontFamily': LEGACY_STYLE['fontFamily'],
        'fontSize': font_size,
        'fill': LEGACY_STYLE['fill'],
        'strokeWidth': 0,
        'background': None,
        'shadow': 'none',
        'center': [540, (top + bottom) / 2],
        'safeRect': list(TITLE_SAFE_RECT),
        'bottomInsetPx': TITLE_BOTTOM_INSET_PX,
        'contentTopBoundary': CONTENT_TOP_BOUNDARY,
        'startFrame': 0,
        'endFrame': ctas[0]['startFrame'],
        'fontFile': str(font_file.resolve()),
        'lines': [text],
        'lineLayouts': [{'visibleRect': rect}],
        'visibleRect': rect,
        'layerFile': layer_file,
    }
    return config, image


def _prepare_legacy_title(text, font_file, lines, layer_file, end_frame):
    _validate_font(font_file, text)
    font = ImageFont.truetype(str(font_file), LEGACY_STYLE['fontSize'])
    lines = [text] if lines is None else lines
    if not isinstance(lines,list) or not 1 <= len(lines) <= 2 or any(not isinstance(s,str) or not s.strip() for s in lines):
        raise ValueError('标题必须为一行或两行非空文本')
    if ''.join(lines) != text:
        raise ValueError('顶部换行合并后须逐字等于confirmedTitle.text')
    if len(lines) == 2 and _line_pixels(text,font).width <= LEGACY_STYLE['safeRect'][2]:
        raise ValueError('标题可单行容纳，应优先单行')
    glyphs = [_line_pixels(s,font) for s in lines]
    height = sum(g.height for g in glyphs) + LEGACY_STYLE['lineGapPx']*(len(glyphs)-1)
    width = max(g.width for g in glyphs)
    if width > 920 or height > 188:
        raise ValueError('标题超出顶部边界；旧版标题超出已保存的安全区')
    image = Image.new('RGBA',(1080,1920))
    top = round(LEGACY_STYLE['center'][1]-height/2)
    layouts = []
    for glyph in glyphs:
        left=round(LEGACY_STYLE['center'][0]-glyph.width/2)
        image.alpha_composite(glyph,(left,top))
        layouts.append({'visibleRect':[left,top,glyph.width,glyph.height]})
        top += glyph.height + LEGACY_STYLE['lineGapPx']
    bbox=image.getchannel('A').getbbox()
    if not (80<=bbox[0] and bbox[2]<=1000 and 32<=bbox[1] and bbox[3]<=220):
        raise ValueError('实际标题alpha越出顶部边界')
    center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2]
    if any(abs(a-b)>.5 for a,b in zip(center,LEGACY_STYLE['center'])):
        raise ValueError('标题实际字形中心偏离固定中心')
    config={**LEGACY_STYLE,'fontFile':str(font_file.resolve()),'lines':lines,
            'lineLayouts':layouts,'layerFile':layer_file,
            'visibleRect':[bbox[0],bbox[1],bbox[2]-bbox[0],bbox[3]-bbox[1]],
            'endFrame':end_frame}
    return config,image


def validate_header_title(manifest, root, require_layer=True):
    if 'confirmedTitle' not in manifest and 'headerTitle' not in manifest:
        return None
    header=manifest.get('headerTitle')
    if not isinstance(header,dict):raise ValueError('已确认统一标题需要headerTitle配置')
    expected,image=prepare_header_title(manifest,root,header.get('lines'),header.get('layerFile'),
                                        layout_version=header.get('layoutVersion',1))
    if header != expected:
        raise ValueError('顶部标题排版/样式/时段或字形度量过期，须从同一标题重新prepare')
    if require_layer:
        with Image.open(Path(root)/header['layerFile']) as actual:
            if actual.mode!='RGBA' or actual.size!=(1080,1920) or not np.array_equal(np.asarray(actual),np.asarray(image)):
                raise ValueError('顶部标题运行图必须精确等于同一真实字体排版的RGBA')
    return header


def title_visible_at(header, frame):
    return bool(header and header['startFrame'] <= frame < header['endFrame'])


def overlay_header(image, manifest, root, frame):
    header=validate_header_title(manifest,root)
    result=image.convert('RGBA')
    if title_visible_at(header,frame):
        with Image.open(Path(root)/header['layerFile']) as layer:result.alpha_composite(layer)
    return result


def validate_header_content_clearance(manifest, sources, masks, prepared):
    if 'headerTitle' not in manifest:return
    boundary = header_content_top(manifest['headerTitle'])
    for (ident, (_, ink, tone)), mask in zip(sources.items(), masks):
        if np.any(((ink | tone) & mask)[:boundary]):
            raise ValueError(f'{ident}: 正文知识不能进入顶部0–{boundary}px辅助标题区')
    for ident, data in prepared.items():
        if np.any(data[0][:boundary, :, 3] > 0):
            raise ValueError(f'{ident}: 知识标注不能进入顶部0–{boundary}px辅助标题区')


def header_content_top(header):
    return CONTENT_TOP_BOUNDARY if header.get('layoutVersion') == 2 else 252


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--lines',nargs='+',help='可显式提供且只能提供一行确认原文')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args();manifest=json.loads(args.manifest.read_text())
    if args.check:
        validate_header_title(manifest,args.root)
        print('标题字形、共用文字、样式、布局、实际RGBA及CTA时段已机械核对。');return
    header,image=prepare_header_title(manifest,args.root,args.lines)
    dest=args.root/header['layerFile'];dest.parent.mkdir(parents=True,exist_ok=True)
    image.save(dest)
    manifest['headerTitle']=header
    args.manifest.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print('已从用户确认标题准备独立顶部运行层；不生成封面或发布文案。')


if __name__=='__main__':main()
