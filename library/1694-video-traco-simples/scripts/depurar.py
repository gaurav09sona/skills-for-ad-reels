"""Inspeciona um instante: python tools/depurar.py <video> <tempo> <expressao JS>."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import achar_node, rodar
from skill_paths import achar_motor


def main():
    motor = achar_motor(__file__, "dbg.mjs")
    node = achar_node()
    if not motor or not node:
        print("Falta o motor de depuração ou Node >= 20; confira a origem da skill e preparar.py.")
        return 3
    return rodar([node, str(motor), *sys.argv[1:]], cwd=Path.cwd()).returncode


if __name__ == "__main__":
    sys.exit(main())
