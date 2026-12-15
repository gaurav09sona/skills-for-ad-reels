from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


ALLOWED = {
    "text2image": {"prompt","session","ratio","resolution_type","model_version","generate_num","poll"},
    "image2video": {"image","prompt","duration","video_resolution","model_version","session","poll"},
    "frames2video": {"first","last","prompt","session","duration","video_resolution","model_version","poll"},
    "multiframe2video": {"images","prompt","duration","transition_prompt","transition_duration","session","poll"},
    "multimodal2video": {"image","video","audio","prompt","duration","ratio","video_resolution","model_version","session","poll"},
    "text2video": {"prompt","session","duration","ratio","video_resolution","model_version","poll"},
}
REPEAT = {"image","video","audio","transition_prompt","transition_duration"}
FLAGS = {
    "transition_prompt": "--transition-prompt",
    "transition_duration": "--transition-duration",
}
SENSITIVE = re.compile(r"(?i)(access[_-]?token|refresh[_-]?token|cookie|authorization|device_code|user_code)")


def executable() -> str:
    configured=os.environ.get("DREAMINA_CLI")
    if configured:
        path=Path(configured).expanduser()
        if not path.is_file(): raise SystemExit("DREAMINA_CLI does not point to a file")
        return str(path)
    found=shutil.which("dreamina")
    if not found: raise SystemExit("dreamina CLI not found; set DREAMINA_CLI or add it to PATH")
    return found


def sanitize(text: str) -> str:
    home=str(Path.home())
    text=text.replace(home,"${HOME}").replace(home.replace("\\","/"),"${HOME}")
    lines=[]
    for line in text.splitlines():
        if SENSITIVE.search(line):
            key=line.split(":",1)[0].split("=",1)[0]
            line=f"{key}: [REDACTED]"
        lines.append(line)
    return "\n".join(lines)


def run(args: list[str], capture=True) -> subprocess.CompletedProcess:
    p=subprocess.run([executable(),*args],capture_output=capture,text=True,
                     encoding="utf-8",errors="replace",check=False)
    if capture:
        output=sanitize((p.stdout or "")+("\n"+p.stderr if p.stderr else ""))
        if output.strip(): print(output.strip())
    if p.returncode: raise SystemExit(p.returncode)
    return p


def build(job: dict) -> list[str]:
    kind=job.get("kind")
    if kind not in ALLOWED: raise SystemExit(f"Unsupported kind: {kind}")
    unknown=set(job)-ALLOWED[kind]-{"kind"}
    if unknown: raise SystemExit(f"Unknown keys: {sorted(unknown)}")
    args=[kind]
    if "session" not in job and os.environ.get("DREAMINA_SESSION"):
        job=dict(job)
        job["session"]=int(os.environ["DREAMINA_SESSION"])
    for key,value in job.items():
        if key=="kind" or value is None: continue
        flag=FLAGS.get(key,"--"+key)
        values=value if isinstance(value,list) else [value]
        if isinstance(value,list) and key not in REPEAT and key!="images":
            raise SystemExit(f"{key} does not accept a list")
        if key=="images":
            args += ["--images", ",".join(str(Path(x).expanduser()) for x in values)]
        else:
            for item in values:
                if key in {"image","video","audio","first","last"}:
                    item=str(Path(str(item)).expanduser())
                args += [flag, str(item)]
    return args


def main() -> None:
    ap=argparse.ArgumentParser()
    sub=ap.add_subparsers(dest="command",required=True)
    sub.add_parser("doctor")
    sub.add_parser("credit")
    submit=sub.add_parser("submit");submit.add_argument("job");submit.add_argument("--execute",action="store_true")
    poll=sub.add_parser("poll");poll.add_argument("submit_id");poll.add_argument("--download-dir")
    listing=sub.add_parser("list");listing.add_argument("--status");listing.add_argument("--limit",type=int,default=20)
    ns=ap.parse_args()
    if ns.command=="doctor":
        print(json.dumps({"cli":Path(executable()).name,"available":True},ensure_ascii=False))
        run(["version"]);return
    if ns.command=="credit":run(["user_credit"]);return
    if ns.command=="submit":
        job=json.loads(Path(ns.job).read_text(encoding="utf-8"))
        args=build(job)
        printable=[Path(a).name if (":" in a or a.startswith("/")) else a for a in args]
        if not ns.execute:
            print(json.dumps({"dry_run":True,"command":printable},ensure_ascii=False,indent=2));return
        run(args);return
    if ns.command=="poll":
        args=["query_result","--submit_id",ns.submit_id]
        if ns.download_dir:args+=["--download_dir",str(Path(ns.download_dir))]
        run(args);return
    args=["list_task","--limit",str(ns.limit)]
    if ns.status:args+=["--gen_status",ns.status]
    run(args)


if __name__=="__main__":main()
