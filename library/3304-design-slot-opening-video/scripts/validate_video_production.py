import argparse
import hashlib
import json
from pathlib import Path


BIBLE_KEYS = ("themeId", "style", "palette", "rules", "conceptPaths")
HASH_KEYS = ("planLockHash", "visualBibleHash", "manifestHash")
VIDEO_FILES = ("opening-direction.json", "opening-prompts.json", "generation-log.json")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path, label: str, errors: list[str]) -> dict | None:
    if not path.is_file():
        errors.append(f"missing file: {label}")
        return None
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"invalid JSON: {label}: {exc}")
        return None
    if not isinstance(value, dict):
        errors.append(f"invalid JSON: {label}: expected object")
        return None
    return value


def non_empty_string(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    bible_path = root / "visual-production" / "visual-bible.json"
    manifest_path = root / "manifest.json"
    bible = load(bible_path, "visual-production/visual-bible.json", errors)
    manifest = load(manifest_path, "manifest.json", errors)
    if bible is not None:
        if bible.get("schemaVersion") != "2.0":
            errors.append("planning-gap: visual bible schemaVersion must be 2.0")
        for key in BIBLE_KEYS:
            if key not in bible:
                errors.append(f"planning-gap: visual bible missing field: {key}")
        if "style" in bible and not non_empty_string(bible.get("style")):
            errors.append("planning-gap: visual bible style must be a non-empty string")
        if "palette" in bible and (not isinstance(bible.get("palette"), list) or not bible["palette"]):
            errors.append("planning-gap: visual bible palette must be a non-empty list")
    if bible is None or manifest is None or errors:
        return errors

    bible_hash = digest(bible_path)
    manifest_hash = digest(manifest_path)
    lock_path = root / "plan" / "plan-lock.json"
    lock_hash = digest(lock_path) if lock_path.is_file() else ""
    expected = {"planLockHash": lock_hash, "visualBibleHash": bible_hash, "manifestHash": manifest_hash}

    if manifest.get("visualBibleHash") != bible_hash:
        errors.append("manifest visualBibleHash mismatch")
    if manifest.get("planLockHash") != lock_hash:
        errors.append("manifest planLockHash mismatch")

    assets_by_id: dict[str, list[dict]] = {}
    assets_by_path: dict[str, dict] = {}
    manifest_assets = manifest.get("assets")
    for asset in manifest_assets if isinstance(manifest_assets, list) else []:
        if isinstance(asset, dict) and non_empty_string(asset.get("checklistId")):
            assets_by_id.setdefault(asset["checklistId"], []).append(asset)
            if non_empty_string(asset.get("path")):
                assets_by_path[asset["path"]] = asset
                if not (root / asset["path"]).is_file():
                    errors.append(f"manifest missing asset file: {asset['path']}")

    video = root / "video-production"
    direction = load(video / VIDEO_FILES[0], f"video-production/{VIDEO_FILES[0]}", errors)
    prompts_doc = load(video / VIDEO_FILES[1], f"video-production/{VIDEO_FILES[1]}", errors)
    log = load(video / VIDEO_FILES[2], f"video-production/{VIDEO_FILES[2]}", errors)

    for label, doc in zip(VIDEO_FILES, (direction, prompts_doc, log)):
        if doc is None:
            continue
        if doc.get("schemaVersion") != "1.0":
            errors.append(f"{label} schemaVersion must be 1.0")
        for key in HASH_KEYS:
            if doc.get(key) != expected[key]:
                errors.append(f"{label} {key} mismatch")

    def check_reference_bytes(asset: dict, rel_path: str, label: str) -> None:
        file_path = root / rel_path
        if not file_path.is_file():
            errors.append(f"{label} missing reference file: {rel_path}")
        elif asset.get("sha256") != digest(file_path):
            errors.append(f"{label} reference bytes mismatch manifest sha256: {rel_path}")

    direction_ids: set[str] = set()
    direction_paths: set[str] = set()
    if direction is not None:
        if direction.get("themeId") != bible.get("themeId"):
            errors.append("opening-direction themeId does not match visual bible")
        for field in ("event", "attentionRoute"):
            if not non_empty_string(direction.get(field)):
                errors.append(f"opening-direction {field} is empty")
        refs = direction.get("referenceImages")
        if not isinstance(refs, list) or not refs:
            errors.append("opening-direction referenceImages must be a non-empty list")
            refs = []
        for ref in refs:
            if not isinstance(ref, dict) or not non_empty_string(ref.get("checklistId")) or not non_empty_string(ref.get("path")):
                errors.append("opening-direction referenceImages entry malformed")
                continue
            asset = assets_by_path.get(ref["path"])
            if asset is None or asset.get("checklistId") != ref["checklistId"]:
                errors.append(f"opening-direction references unknown checklistId: {ref['checklistId']}")
                continue
            direction_ids.add(ref["checklistId"])
            direction_paths.add(ref["path"])
            check_reference_bytes(asset, ref["path"], "opening-direction")

    prompts_by_id: dict[str, dict] = {}
    style_sentence = bible["style"] if non_empty_string(bible.get("style")) else ""
    prompts = prompts_doc.get("prompts") if prompts_doc is not None else None
    if prompts_doc is not None and (not isinstance(prompts, list) or not prompts):
        errors.append("opening-prompts prompts must be a non-empty list")
        prompts = []
    for prompt in prompts or []:
        if not isinstance(prompt, dict) or not non_empty_string(prompt.get("id")):
            errors.append("opening-prompts prompt entry malformed")
            continue
        prompt_id = prompt["id"]
        prompts_by_id[prompt_id] = prompt
        for field in ("title", "aspectRatio"):
            if not non_empty_string(prompt.get(field)):
                errors.append(f"opening-prompts {field} is empty: {prompt_id}")
        compiled = prompt.get("compiledPrompt")
        if not non_empty_string(compiled):
            errors.append(f"opening-prompts compiledPrompt is empty: {prompt_id}")
        else:
            first_paragraph = compiled.strip().split("\n\n", 1)[0]
            if style_sentence and style_sentence not in first_paragraph:
                errors.append(f"opening-prompts first paragraph must contain the visual bible style sentence verbatim: {prompt_id}")
            if "AUDIO:" not in compiled:
                errors.append(f"opening-prompts compiledPrompt missing AUDIO paragraph: {prompt_id}")
        duration = prompt.get("durationSeconds")
        if not isinstance(duration, int) or isinstance(duration, bool) or duration <= 0:
            errors.append(f"opening-prompts durationSeconds invalid: {prompt_id}")
        ref_ids = prompt.get("referenceChecklistIds")
        if not isinstance(ref_ids, list) or not ref_ids:
            errors.append(f"opening-prompts referenceChecklistIds must be a non-empty list: {prompt_id}")
            ref_ids = []
        for checklist_id in ref_ids:
            if not non_empty_string(checklist_id) or checklist_id not in assets_by_id:
                errors.append(f"opening-prompts references unknown checklistId: {checklist_id} ({prompt_id})")
            elif checklist_id not in direction_ids:
                errors.append(f"opening-prompts reference not recorded in opening-direction: {checklist_id} ({prompt_id})")

    declared_union: set[str] = set()
    for prompt in prompts_by_id.values():
        declared = prompt.get("referenceChecklistIds")
        if isinstance(declared, list):
            declared_union.update(cid for cid in declared if isinstance(cid, str))
    if direction is not None and direction_ids != declared_union:
        errors.append("opening-direction referenceImages do not match the union of prompt referenceChecklistIds")

    records = log.get("records") if log is not None else None
    if log is not None and (not isinstance(records, list) or not records):
        errors.append("generation-log records must be a non-empty list")
        records = []
    log_paths_union: set[str] = set()
    for record in records or []:
        if not isinstance(record, dict):
            errors.append("generation-log record malformed")
            continue
        prompt_id = record.get("promptId")
        prompt = None
        if not non_empty_string(prompt_id):
            errors.append("generation-log promptId malformed")
        else:
            prompt = prompts_by_id.get(prompt_id)
            if prompt is None:
                errors.append(f"generation-log references unknown promptId: {prompt_id}")
        actual = record.get("actualPrompt")
        if not non_empty_string(actual):
            errors.append(f"generation-log actualPrompt is empty: {prompt_id}")
        elif prompt is not None and actual != prompt.get("compiledPrompt"):
            errors.append(f"generation-log actualPrompt differs from compiledPrompt: {prompt_id}")
        for field in ("tool", "submitId", "rawOutput"):
            if not non_empty_string(record.get(field)):
                errors.append(f"generation-log {field} is empty: {prompt_id}")
        if not isinstance(record.get("regenerated"), bool):
            errors.append(f"generation-log regenerated must be a boolean: {prompt_id}")
        final_path = record.get("finalPath")
        if not non_empty_string(final_path) or not (root / final_path).is_file():
            errors.append(f"generation-log missing final video: {final_path}")
        ref_paths = record.get("referenceImages")
        if not isinstance(ref_paths, list) or not ref_paths:
            errors.append(f"generation-log referenceImages must be a non-empty list: {prompt_id}")
            ref_paths = []
        used_ids: set[str] = set()
        for rel_path in ref_paths:
            if not non_empty_string(rel_path):
                errors.append("generation-log referenceImages entry malformed")
                continue
            asset = assets_by_path.get(rel_path)
            if asset is None:
                errors.append(f"generation-log reference image not in manifest: {rel_path}")
                continue
            used_ids.add(asset["checklistId"])
            log_paths_union.add(rel_path)
            if rel_path not in direction_paths:
                errors.append(f"generation-log reference not recorded in opening-direction: {rel_path}")
            check_reference_bytes(asset, rel_path, "generation-log")
        if prompt is not None:
            declared = prompt.get("referenceChecklistIds")
            declared_ids = {cid for cid in declared if isinstance(cid, str)} if isinstance(declared, list) else set()
            if used_ids != declared_ids:
                errors.append(f"generation-log reference images do not match prompt referenceChecklistIds: {prompt_id}")

    covered_prompt_ids: set[str] = set()
    for record in records or []:
        if isinstance(record, dict):
            prompt_id = record.get("promptId")
            if non_empty_string(prompt_id):
                covered_prompt_ids.add(prompt_id)
    for prompt_id in prompts_by_id:
        if prompt_id not in covered_prompt_ids:
            errors.append(f"generation-log missing record for promptId: {prompt_id}")

    if direction is not None and log is not None and direction_paths != log_paths_union:
        errors.append("opening-direction referenceImages do not match the union of generation-log reference images")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an opening video production package.")
    parser.add_argument("game_root", type=Path)
    args = parser.parse_args()
    errors = validate(args.game_root)
    if errors:
        print("\n".join(errors))
        return 1
    print("video production package: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
