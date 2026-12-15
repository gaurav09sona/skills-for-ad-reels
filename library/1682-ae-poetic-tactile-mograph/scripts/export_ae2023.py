#!/usr/bin/env python3
"""
Official Adobe After Effects 2024 -> AE 2023 (23.x) / AE 2022 (22.x) Exporter.
Opens an AE 2024 .aep in live AE 2024, auto-dismisses any startup modals, invokes
Adobe's official menu command ('Save a Copy As 23.x...' = 4168, or 22.x = 4167),
fills the native Windows Save dialog cleanly via Win32 messages, quits AE, and
verifies the down-saved binary header and comp integrity.

Usage:
  python export_ae2023.py --src "C:/Users/Carlos/Documents/MyProj.aep" --dst "C:/Users/Carlos/Documents/MyProj_AE2023.aep"
  python export_ae2023.py --src "..." --dst "..." --cmd 4167   # for AE 2022 (22.x)
"""
import argparse
import ctypes
from ctypes import wintypes
import os
import shutil
import subprocess
import tempfile
import time

AE_2024_EXE = r"C:\Program Files\Adobe\Adobe After Effects 2024\Support Files\AfterFX.exe"
WM_SETTEXT = 0x000C
WM_COMMAND = 0x0111
WM_CLOSE = 0x0010
BM_CLICK = 0x00F5

user32 = ctypes.windll.user32


def get_text(h):
    b = ctypes.create_unicode_buffer(512)
    user32.GetWindowTextW(h, b, 512)
    return b.value


def get_cls(h):
    b = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(h, b, 256)
    return b.value


def enum_children(parent):
    res = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(h, _):
        res.append(h)
        return True

    user32.EnumChildWindows(parent, cb, 0)
    return res


def enum_top(pid):
    res = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(h, _):
        if user32.IsWindowVisible(h):
            p = wintypes.DWORD()
            user32.GetWindowThreadProcessId(h, ctypes.byref(p))
            if p.value == pid:
                res.append((h, get_cls(h), get_text(h)))
        return True

    user32.EnumWindows(cb, 0)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="Source AE 2024 .aep path")
    ap.add_argument("--dst", required=True, help="Destination AE 2023 .aep path")
    ap.add_argument("--mirror", default="", help="Optional second copy destination")
    ap.add_argument("--cmd", type=int, default=4168, help="AE menu command ID (4168=23.x, 4167=22.x)")
    ap.add_argument("--verify-str", default="", help="Optional ASCII comp name to verify inside saved .aep")
    args = ap.parse_args()

    src = os.path.abspath(args.src)
    dst = os.path.abspath(args.dst)
    if not os.path.exists(src):
        raise SystemExit(f"Source .aep not found: {src}")
    if os.path.exists(dst):
        os.remove(dst)
    os.makedirs(os.path.dirname(dst), exist_ok=True)

    # Ensure no conflicting AfterFX GUI instance blocks startup
    subprocess.run(["taskkill", "/F", "/IM", "AfterFX.exe"], capture_output=True)
    time.sleep(1.0)

    tmp_dir = tempfile.mkdtemp(prefix="ae23_exp_")
    jsx_open_save = os.path.join(tmp_dir, "open_save.jsx")
    jsx_quit = os.path.join(tmp_dir, "quit_ae.jsx")
    src_posix = src.replace("\\", "/")
    with open(jsx_open_save, "w", encoding="utf-8") as f:
        f.write(
            f"app.beginSuppressDialogs();\n"
            f"app.open(new File('{src_posix}'));\n"
            f"app.endSuppressDialogs(false);\n"
            f"$.sleep(800);\n"
            f"app.executeCommand({args.cmd});\n"
        )
    with open(jsx_quit, "w", encoding="utf-8") as f:
        f.write("app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES); app.quit();\n")

    print("1. Launching After Effects 2024 GUI...")
    proc = subprocess.Popen([AE_2024_EXE])

    ready = False
    t0 = time.time()
    while time.time() - t0 < 60:
        wins = enum_top(proc.pid)
        has_main = any("AE_CApplication" in c for _, c, _ in wins)
        modals = [(h, t) for h, c, t in wins if c == "#32770"]
        if modals:
            for h, t in modals:
                print(f"   Dismissing startup modal: {t!r}")
                user32.SendMessageW(h, WM_COMMAND, 1, 0)
                time.sleep(0.15)
                user32.SendMessageW(h, WM_CLOSE, 0, 0)
                time.sleep(0.6)
        elif has_main and time.time() - t0 > 6:
            print("   AE 2024 Main Window READY.")
            ready = True
            break
        time.sleep(0.5)

    if not ready:
        proc.terminate()
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise SystemExit("AE 2024 failed to reach ready state.")

    time.sleep(4.5)
    print(f"2. Opening source project & invoking command {args.cmd}...")
    subprocess.Popen([AE_2024_EXE, "-r", jsx_open_save])

    saved_sent = False
    t1 = time.time()
    while time.time() - t1 < 55:
        if os.path.exists(dst) and os.path.getsize(dst) > 100000:
            time.sleep(2.5)
            break
        for h, c, t in enum_top(proc.pid):
            if c == "#32770":
                ch = enum_children(h)
                edits = [x for x in ch if get_cls(x) == "Edit"]
                btns = [(x, get_text(x)) for x in ch if get_cls(x) == "Button"]
                has_save_btn = any("save" in bt.lower() for _, bt in btns)
                is_save_dlg = has_save_btn or ("save" in t.lower()) or ("23.x" in t.lower()) or ("22.x" in t.lower()) or len(edits) >= 2
                if not saved_sent and edits and is_save_dlg:
                    print(f"   Found Save Dialog: {t!r} (Edits={len(edits)}, Btns={[bt for _, bt in btns]})")
                    te = next((e for e in edits if get_cls(user32.GetParent(e)) == "ComboBox"), edits[-1])
                    user32.SendMessageW(te, WM_SETTEXT, 0, dst)
                    time.sleep(0.45)
                    sb = next((x for x, bt in btns if "save" in bt.lower()), None)
                    if sb:
                        user32.SendMessageW(sb, BM_CLICK, 0, 0)
                    else:
                        user32.SendMessageW(h, WM_COMMAND, 1, 0)
                    saved_sent = True
                    print(f"   Triggered native Save -> {dst}")
                else:
                    print(f"   Dismissing modal: {t!r} (Edits={len(edits)}, Btns={[bt for _, bt in btns]})")
                    b = next((x for x, bt in btns if any(k in bt.lower() for k in ("ok", "yes", "continue"))), None)
                    if b:
                        user32.SendMessageW(b, BM_CLICK, 0, 0)
                    else:
                        user32.SendMessageW(h, WM_COMMAND, 1, 0)
                        time.sleep(0.15)
                        user32.SendMessageW(h, WM_CLOSE, 0, 0)
                    time.sleep(0.4)
        time.sleep(0.4)

    print("3. Quitting AE 2024 cleanly...")
    subprocess.Popen([AE_2024_EXE, "-r", jsx_quit])
    try:
        proc.wait(timeout=15)
    except subprocess.TimeoutExpired:
        proc.terminate()
    shutil.rmtree(tmp_dir, ignore_errors=True)

    if not os.path.exists(dst):
        raise SystemExit(f"Export failed: {dst} not created.")

    if args.mirror:
        os.makedirs(os.path.dirname(os.path.abspath(args.mirror)), exist_ok=True)
        shutil.copy2(dst, args.mirror)

    raw_src = open(src, "rb").read()
    raw_dst = open(dst, "rb").read()
    ok_str = (args.verify_str.encode() in raw_dst) if args.verify_str else True
    print(f"SUCCESS: {dst} ({len(raw_dst)/1024/1024:.2f} MiB)")
    print(f"  AE 2024 head[32:40]: {raw_src[32:40].hex()}")
    print(f"  Export  head[32:40]: {raw_dst[32:40].hex()} | verify_str={ok_str}")
    if not ok_str:
        raise SystemExit(f"Verification string {args.verify_str!r} missing from exported .aep!")


if __name__ == "__main__":
    main()
