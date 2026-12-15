#!/usr/bin/env python3
"""校验 Markdown 里的图片引用。

用法：
    python3 scripts/check/check_images.py content/K8s集群
    python3 scripts/check/check_images.py content/x/blog/某篇.md
    python3 scripts/check/check_images.py content --quiet
    python3 scripts/check/check_images.py content --list-orphans
    python3 scripts/check/check_images.py content --no-fix   # 只报告，不改写

设计
----
- **单遍扫描**：每个 .md 只读一次、只 mask 一次。每行先规范化图片目标
  （去掉 ``<...>`` 包裹、空白转百分号编码），记下警告，再用规范化后的目标
  继续做存在性/格式检查——不需要"先修一遍再查一遍"。
- **单一问题模型**：所有结果都是 ``Issue``，种类（kind）在 ``KINDS`` 表里集中
  定义图标、文案和严重级别；输出、合计、退出码都从这一张表推导。
- **severity 决定退出码**：``error`` 让退出码变 1，``warning`` 只提示。
  路径含空格是 warning，且默认自动改写（``--no-fix`` 只报告不改写）。

检查项
------
  ❌ 1. 引用的图片按相对路径能在磁盘上找到（兼容 %20/%29 与 <...> 写法）；
  ❌ 2. 是普通文件、不是 0 字节；
  ❌ 3. 扩展名与实际文件头一致；
  ⚠️ 4. 图片路径里不含空白字符（空格/制表符/全角空格），默认自动改写为
        %20/%09/%E3%80%80，并把 <...> 改回普通链接（括号随之转义为 %28/%29）；
  ⚠️ 5. 扩展名在发布白名单内。
另外提示：未被任何文章引用的孤儿图。只传单个 .md 文件时不做孤儿检查。

退出码：0 = 通过（含警告）；1 = 有 error 级问题；2 = 用法错误。
"""

import argparse
import os
import posixpath
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote, unquote

# ---------------------------------------------------------------- 常量
ASSET_EXTS = {
    ".webp", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".avif", ".bmp", ".ico", ".pdf",
}
IMAGE_EXTS = ASSET_EXTS - {".pdf"}
EXT_FORMAT = {
    ".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".gif": "gif",
    ".webp": "webp", ".avif": "avif", ".bmp": "bmp", ".ico": "ico", ".svg": "svg",
}

IMG_RE = re.compile(
    r'!\[[^\]]*\]\(\s*(<[^>]*>|(?:[^()\n]|\([^()\n]*\))*?)(?:\s+"[^"]*")?\s*\)'
)
IMG_TAG_RE = re.compile(r'<img\b[^>]*?\bsrc\s*=\s*["\']([^"\']+)["\']', re.I)
SCHEME_RE = re.compile(r'^[a-zA-Z][a-zA-Z0-9+.\-]*:')
SVG_RE = re.compile(
    r'^\ufeff?\s*(<\?xml[\s\S]*?\?>\s*)?(<!--[\s\S]*?-->\s*)*'
    r'(<!DOCTYPE[\s\S]*?>\s*)?<svg',
    re.I,
)


@dataclass
class Issue:
    """一条检查结果。severity 由 KINDS 按 kind 查得，不在这里存。"""

    kind: str
    ref: str            # "path/to/blog.md:12"
    detail: str         # 具体说明（缺失的目标、实际文件头等）
    fixed: bool = False  # 该问题是否已被自动改写（目前只有 space 会）


# kind -> (图标, 文案, severity)
KINDS = {
    "missing": ("❌", "文件不存在", "error"),
    "notfile": ("❌", "不是文件（是个目录）", "error"),
    "empty": ("❌", "0 字节", "error"),
    "format": ("❌", "格式与扩展名不符", "error"),
    "space": ("⚠️ ", "图片路径含空格", "warning"),
    "unpublished": ("⚠️ ", "不会上站（扩展名不在发布白名单）", "warning"),
}
# 报告顺序：错误在前，警告在后
KIND_ORDER = ["missing", "notfile", "empty", "format", "space", "unpublished"]
MAX_PER_KIND = 30


# ---------------------------------------------------------------- 目标解析
def is_external(target: str) -> bool:
    return (
        not target
        or target.startswith("#")
        or target.startswith("//")
        or target.startswith("/")
        or bool(SCHEME_RE.match(target))
    )


def mask_code(text: str) -> list[str]:
    """把围栏代码块和行内代码挖空，保留行数，行号不变。"""
    result = []
    in_fence = False
    mark = ""
    for line in text.split("\n"):
        m = re.match(r'^\s*(`{3,}|~{3,})', line)
        if not in_fence and m:
            in_fence = True
            mark = m.group(1)
            result.append("")
            continue
        if in_fence:
            if m and m.group(1)[0] == mark[0] and len(m.group(1)) >= len(mark):
                in_fence = False
            result.append("")
            continue
        result.append(re.sub(r'`[^`\n]*`', '', line))
    return result


def iter_targets(line: str) -> list[str]:
    """按出现顺序返回一行里的所有图片目标（Markdown 语法 + <img src>）。"""
    found = [(m.start(), m.group(1)) for m in IMG_RE.finditer(line)]
    found += [(m.start(), m.group(1)) for m in IMG_TAG_RE.finditer(line)]
    return [target for _, target in sorted(found)]


def candidates(target: str) -> list[str]:
    """目标 -> 候选相对路径。先按 # 切锚点，再解码百分号编码。"""
    specs = []
    hash_pos = target.find("#")
    if hash_pos >= 0:
        specs.extend([target[:hash_pos], target])
    else:
        specs.append(target)
    out = []
    for spec in specs:
        decoded = unquote(spec)
        norm = posixpath.normpath(decoded.replace("\\", "/"))
        if norm not in out:
            out.append(norm)
    return out


def percent_encode_whitespace(target: str) -> str:
    """把路径里的空白字符转成百分号编码：空格 -> %20，制表符 -> %09。"""
    return "".join(quote(ch, safe="") if ch.isspace() else ch for ch in target)


def normalize_target(target: str) -> tuple[str, bool]:
    """规范化图片目标，返回 (新目标, 是否改动)。

    去空白边、去掉 ``<...>`` 包裹、把空白改成百分号编码。``<...>`` 不是转义空格的
    正确做法，所以改回普通链接；去掉尖括号后 ``(``/``)`` 会截断 Markdown 链接，
    顺带转义为 %28/%29。外链和已规范的目标原样返回。
    """
    lead = target[:len(target) - len(target.lstrip())]
    trail = target[len(target.rstrip()):]
    core = target.strip()
    wrapped = core.startswith("<") and core.endswith(">")
    inner = core[1:-1] if wrapped else core
    if not any(ch.isspace() for ch in inner) or is_external(inner.strip()):
        return target, False
    fixed = percent_encode_whitespace(inner)
    if wrapped:
        fixed = fixed.replace("(", "%28").replace(")", "%29")
    return lead + fixed + trail, True


def fix_line_spaces(line: str, allowed: set[str] | None = None) -> tuple[str, list[tuple[str, str]]]:
    """把一行里图片目标的空白改写成百分号编码，返回 (新行, [(原目标, 新目标)])。

    ``allowed`` 限定只改写这些目标（调用方传入 mask 后的目标集合），避免误改
    行内代码里的同名写法。
    """
    fixes: list[tuple[str, str]] = []

    def rewrite(dest: str) -> str:
        if allowed is not None and dest.strip() not in allowed:
            return dest
        new_dest, changed = normalize_target(dest)
        if changed:
            fixes.append((dest, new_dest))
        return new_dest

    def substitute(pattern: re.Pattern, text: str) -> str:
        def repl(m: re.Match) -> str:
            whole = m.group(0)
            start = m.start(1) - m.start(0)
            end = m.end(1) - m.start(0)
            return whole[:start] + rewrite(m.group(1)) + whole[end:]
        return pattern.sub(repl, text)

    return substitute(IMG_TAG_RE, substitute(IMG_RE, line)), fixes


# ---------------------------------------------------------------- 文件工具
def sniff(file: Path) -> str:
    try:
        with file.open("rb") as f:
            b = f.read(512)
    except OSError:
        return "unknown"
    if len(b) >= 8 and b[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if len(b) >= 3 and b[:3] == b"\xff\xd8\xff":
        return "jpeg"
    if len(b) >= 6 and b[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    if len(b) >= 12 and b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return "webp"
    if len(b) >= 12 and b[4:8] == b"ftyp" and b[8:12] in (b"avif", b"avis"):
        return "avif"
    if len(b) >= 2 and b[:2] == b"BM":
        return "bmp"
    if len(b) >= 4 and b[:4] == b"\x00\x00\x01\x00":
        return "ico"
    if b[:4] == b"%PDF":
        return "pdf"
    if SVG_RE.match(b.decode("utf-8", "ignore")):
        return "svg"
    return "unknown"


def walk(root: Path) -> tuple[list[Path], list[Path]]:
    md, img = [], []
    for current, dirs, names in os.walk(root):
        dirs.sort()
        for name in sorted(names):
            p = Path(current) / name
            ext = p.suffix.lower()
            if ext == ".md":
                md.append(p)
            elif ext in IMAGE_EXTS:
                img.append(p)
    return md, img


def rel(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(p)


# ---------------------------------------------------------------- 扫描
def resolve(directory: Path, target: str) -> tuple[Path | None, list[Path]]:
    """按候选路径找文件，返回 (命中的绝对路径 | None, 尝试过的路径)。"""
    tried: list[Path] = []
    for cand in candidates(target):
        for p in (Path(directory, cand).resolve(), Path(cand).resolve()):
            tried.append(p)
            if p.exists():
                return p, tried
    return None, tried


def inspect_file(resolved: Path, ref: str) -> Issue | None:
    """检查一个已存在的目标：普通文件 / 非空 / 白名单 / 文件头。"""
    if not resolved.is_file():
        return Issue("notfile", ref, "目标是目录，不是文件")
    if resolved.stat().st_size == 0:
        return Issue("empty", ref, "文件为 0 字节")
    ext = resolved.suffix.lower()
    if ext not in ASSET_EXTS:
        return Issue("unpublished", ref,
                     f"扩展名 {ext or '(无)'} 不在发布白名单，构建后不会上站")
    if ext in EXT_FORMAT:
        real = sniff(resolved)
        if real != EXT_FORMAT[ext]:
            return Issue("format", ref,
                         f"扩展名 {ext}，实际是 {real if real == 'unknown' else real.upper()}")
    return None


def scan_markdown(md: Path, fix: bool) -> tuple[list[Issue], int, int, set[str]]:
    """扫描一个 .md：单遍读入、单遍 mask，边规范化边检查。

    返回 (问题列表, 图片引用数, 外链数, 被引用的绝对路径集合)。``fix=True`` 时
    把空格改写落盘。
    """
    text = md.read_text(encoding="utf-8")
    raw_lines = text.split("\n")
    masked = mask_code(text)
    issues: list[Issue] = []
    seen: set[str] = set()
    reported: set[tuple[str, str]] = set()
    ref_count = 0
    external_count = 0
    touched = False

    def add(issue: Issue, key: str) -> None:
        if (issue.kind, key) in reported:
            return
        reported.add((issue.kind, key))
        issues.append(issue)

    for lineno, masked_line in enumerate(masked, 1):
        targets = iter_targets(masked_line)
        if not targets:
            continue
        ref = f"{md}:{lineno}"

        # 先修正这一行的空格写法（只动 mask 后出现的目标），再逐个检查
        fixed_line, fixes = fix_line_spaces(
            raw_lines[lineno - 1], {t.strip() for t in targets})
        if fixes and fix:
            raw_lines[lineno - 1] = fixed_line
            touched = True

        for target in targets:
            normalized, changed = normalize_target(target)
            if changed:
                add(Issue("space", ref, f"{target} -> {normalized}", fixed=fix),
                    f"{ref}:{target}")
            ref_count += 1
            if is_external(normalized.strip()):
                external_count += 1
                continue

            resolved, tried = resolve(md.parent, normalized)
            if resolved is None:
                add(Issue("missing", ref, f"目标 {normalized}"),
                    str(tried[0]) if tried else normalized)
                continue
            seen.add(str(resolved))
            issue = inspect_file(resolved, ref)
            if issue:
                add(issue, str(resolved))

    if touched:
        md.write_text("\n".join(raw_lines), encoding="utf-8")
    return issues, ref_count, external_count, seen


# ---------------------------------------------------------------- 报告
def render(issues: list[Issue], orphans: list[Path]) -> None:
    for kind in KIND_ORDER:
        items = [i for i in issues if i.kind == kind]
        if not items:
            continue
        icon, label, _ = KINDS[kind]
        print(f"\n{icon} {label}（{len(items)}）")
        for issue in items[:MAX_PER_KIND]:
            suffix = ""
            if kind == "space":
                suffix = "  [已自动改写]" if issue.fixed else "  [未改写（--no-fix）]"
            print(f"   {issue.ref}")
            print(f"      {issue.detail}{suffix}")
        if len(items) > MAX_PER_KIND:
            print(f"   …另有 {len(items) - MAX_PER_KIND} 条")
        if kind == "space":
            print("   提示：Markdown 链接里的空白必须写成百分号编码——空格 %20、"
                  "制表符 %09；不要用 <...> 包裹，括号要写成 %28/%29")

    if orphans:
        total = sum(p.stat().st_size for p in orphans if p.exists())
        print(f"\n⚠️  存在但没被任何文章引用（{len(orphans)} 个，共 {mb(total)}；"
              f"可删除或挪到别处）")
        for p in orphans[:MAX_PER_KIND]:
            print(f"   {rel(p)}  ({p.stat().st_size // 1024} KB)")
        if len(orphans) > MAX_PER_KIND:
            print(f"   …另有 {len(orphans) - MAX_PER_KIND} 条")


def mb(n: int) -> str:
    return f"{n / 1024 / 1024:.1f} MB"


def count(issues: list[Issue], kind: str) -> int:
    return sum(1 for i in issues if i.kind == kind)


def summarize(issues: list[Issue], files: int, ref_count: int, external_count: int,
              orphans: list[Path], scan_orphans: bool) -> str:
    fixed = sum(1 for i in issues if i.kind == "space" and i.fixed)
    parts = [
        f"{len(issues)} 个问题" if issues else "无问题",
        f"{files} 个 .md",
        f"图片引用 {ref_count} 处"
        + (f"（外链 {external_count}）" if external_count else ""),
        f"缺失 {count(issues, 'missing')}",
        f"非文件 {count(issues, 'notfile')}",
        f"空文件 {count(issues, 'empty')}",
        f"格式不符 {count(issues, 'format')}",
        f"路径含空格 {count(issues, 'space')}（已自动修正 {fixed}）",
        f"未发布 {count(issues, 'unpublished')}",
    ]
    if scan_orphans:
        total = sum(p.stat().st_size for p in orphans if p.exists())
        parts.append(f"未被引用 {len(orphans)}（{mb(total)}）")
    return "合计：" + "，".join(parts)


# ---------------------------------------------------------------- CLI
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="检查 Markdown 图片引用、文件格式与孤儿图。")
    parser.add_argument("paths", nargs="+", help="Markdown 文件或目录")
    parser.add_argument("--quiet", action="store_true", help="只输出合计")
    parser.add_argument("--list-orphans", action="store_true", help="只输出孤儿图路径")
    parser.add_argument("--no-fix", action="store_true",
                        help="路径含空格时只报告，不自动改写 Markdown（仍是警告）")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    quiet = args.quiet or args.list_orphans

    md_files: list[Path] = []
    image_files: list[Path] = []
    scan_orphans = False
    for raw in args.paths:
        p = Path(raw)
        if not p.exists():
            print(f"路径不存在：{raw}", file=sys.stderr)
            return 2
        if p.is_dir():
            scan_orphans = True
            found_md, found_img = walk(p)
            md_files.extend(found_md)
            image_files.extend(found_img)
        else:
            md_files.append(p)

    files = sorted(set(md_files))
    issues: list[Issue] = []
    ref_count = 0
    external_count = 0
    seen: set[str] = set()
    for md in files:
        file_issues, file_refs, file_external, file_seen = scan_markdown(
            md, fix=not args.no_fix)
        issues.extend(file_issues)
        ref_count += file_refs
        external_count += file_external
        seen |= file_seen

    orphans = sorted((p for p in image_files if str(p.resolve()) not in seen),
                     key=lambda p: str(p))

    if args.list_orphans:
        for p in orphans:
            print(p)
        return 0

    if not quiet:
        render(issues, orphans)
    print("\n" + summarize(issues, len(files), ref_count, external_count,
                            orphans, scan_orphans))

    has_error = any(KINDS[i.kind][2] == "error" for i in issues)
    return 1 if has_error else 0


if __name__ == "__main__":
    sys.exit(main())