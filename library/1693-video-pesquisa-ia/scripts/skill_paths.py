"""Localiza skills e motores sem depender do cliente que executa o agente."""
import os
from pathlib import Path


def _existe(path):
    try:
        return path.is_file()
    except OSError:
        return False


def raizes(skill=None):
    """Override neutro, legado explícito, origem local e raízes conhecidas."""
    candidates = []
    for key in ("SKILLS_DIR", "ANTIGRAVITY_SKILLS_DIR", "CLAUDE_SKILLS_DIR"):
        if os.environ.get(key):
            candidates.append(Path(os.environ[key]).expanduser())
    if skill is not None:
        candidates.append(Path(skill).resolve().parent)
    home = Path.home()
    candidates += [home / ".gemini/config/skills", home / ".gemini/antigravity-cli/skills",
                   home / ".gemini/antigravity/skills", home / ".agents/skills", home / ".claude/skills"]
    unique = []
    for path in candidates:
        if path not in unique:
            unique.append(path)
    return unique


def destino(skill):
    """Mantém uma instalação existente; um pacote avulso vai para Antigravity."""
    for key in ("SKILLS_DIR", "ANTIGRAVITY_SKILLS_DIR", "CLAUDE_SKILLS_DIR"):
        if os.environ.get(key):
            return Path(os.environ[key]).expanduser()
    skill = Path(skill).resolve()
    if skill.parent.name == "skills" and skill.parent.parent.name in (
        "config", "antigravity-cli", "antigravity", ".agents", ".agent", ".claude", ".codex"
    ):
        return skill.parent
    return Path.home() / ".gemini/config/skills"


def achar_skill(nome, skill=None):
    if not nome or Path(nome).name != nome or nome in (".", ".."):
        return None
    for root in raizes(skill):
        path = root / nome
        if _existe(path / "SKILL.md"):
            return path
    return None


def achar_motor(script, arquivo="render.mjs"):
    """Funciona dentro da skill, em tools/ novo ou em tools/ antigo com skill.txt."""
    here = Path(script).resolve().parent
    local = here.parent
    if _existe(local / "SKILL.md") and _existe(local / "assets/projeto" / arquivo):
        return local / "assets/projeto" / arquivo
    marker = here / "skill.txt"
    if not _existe(marker):
        return None
    name = marker.read_text(encoding="utf-8-sig").strip()
    if not name or Path(name).name != name or name in (".", ".."):
        return None
    origin = here / "skill-origem.txt"
    saved = None
    if _existe(origin):
        saved = Path(origin.read_text(encoding="utf-8-sig").strip()).expanduser()
    # Overrides permitem mudar a origem após mover a instalação.
    overrides = [Path(os.environ[key]).expanduser() / name
                 for key in ("SKILLS_DIR", "ANTIGRAVITY_SKILLS_DIR", "CLAUDE_SKILLS_DIR")
                 if os.environ.get(key)]
    candidates = list(overrides)
    if saved is not None and saved.name == name:
        candidates.append(saved)
    candidates.extend(root / name for root in raizes(saved))
    for candidate in candidates:
        motor = candidate / "assets/projeto" / arquivo
        if _existe(motor):
            return motor
    return None
