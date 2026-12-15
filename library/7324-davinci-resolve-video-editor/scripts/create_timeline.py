"""Create or load a Resolve project, import media, create a timeline, and optionally render."""

from __future__ import annotations

import argparse
import time
from pathlib import Path

from resolve_env import connect_resolve, resolve_version_string


def existing_project_or_create(project_manager, name: str):
    project = project_manager.LoadProject(name)
    if project is not None:
        return project
    project = project_manager.CreateProject(name)
    if project is None:
        raise RuntimeError(f"Could not load or create project: {name}")
    return project


def import_media(media_storage, media_pool, media_paths):
    paths = [str(Path(path).expanduser().resolve()) for path in media_paths]
    missing = [path for path in paths if not Path(path).exists()]
    if missing:
        raise FileNotFoundError("Missing media files: " + ", ".join(missing))

    clips = media_storage.AddItemListToMediaPool(paths)
    if not clips:
        clips = media_pool.ImportMedia(paths)
    if not clips:
        raise RuntimeError("Resolve did not import any media")
    return clips


def timeline_by_name(project, name: str):
    for index in range(1, project.GetTimelineCount() + 1):
        timeline = project.GetTimelineByIndex(index)
        if timeline and timeline.GetName() == name:
            return timeline
    return None


def create_or_update_timeline(project, media_pool, name: str, clips, append_existing: bool = False):
    timeline = timeline_by_name(project, name)
    existed = timeline is not None
    if timeline is None:
        timeline = media_pool.CreateEmptyTimeline(name)
    if timeline is None:
        raise RuntimeError(f"Could not create timeline: {name}")

    if not project.SetCurrentTimeline(timeline):
        raise RuntimeError(f"Could not set current timeline: {name}")

    existing_items = timeline.GetItemListInTrack("video", 1) or []
    if existed and existing_items and clips and not append_existing:
        raise RuntimeError(
            f"Timeline {name!r} already contains clips. Use --append-existing or choose a new timeline name."
        )

    if clips:
        appended = media_pool.AppendToTimeline(clips)
        if not appended:
            raise RuntimeError("Resolve failed to append clips to the timeline")
    return timeline


def render_current_timeline(resolve, project, output_dir: str, output_name: str, render_preset: str):
    target = Path(output_dir).expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)

    resolve.OpenPage("deliver")
    if render_preset and not project.LoadRenderPreset(render_preset):
        raise RuntimeError(f"Could not load render preset: {render_preset}")
    settings = {
        "TargetDir": str(target),
        "CustomName": output_name,
        "SelectAllFrames": 1,
    }
    if not project.SetRenderSettings(settings):
        raise RuntimeError("Could not set render settings")
    job_id = project.AddRenderJob()
    if not job_id:
        raise RuntimeError("Could not add render job")
    if not project.StartRendering(job_id):
        raise RuntimeError(f"Could not start render job {job_id}")

    while project.IsRenderingInProgress():
        status = project.GetRenderJobStatus(job_id)
        print(f"Render {job_id}: {status}")
        time.sleep(2)
    return project.GetRenderJobStatus(job_id)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    parser.add_argument("--timeline", required=True)
    parser.add_argument("--media", nargs="+", required=True)
    parser.add_argument("--render-dir")
    parser.add_argument("--render-name", default="resolve_export")
    parser.add_argument("--render-preset", default="H.264 Master")
    parser.add_argument("--append-existing", action="store_true", help="Append to a non-empty existing timeline.")
    args = parser.parse_args()

    resolve = connect_resolve()
    print(f"Connected to DaVinci Resolve {resolve_version_string(resolve)}")

    project_manager = resolve.GetProjectManager()
    project = existing_project_or_create(project_manager, args.project)
    media_pool = project.GetMediaPool()
    media_storage = resolve.GetMediaStorage()

    clips = import_media(media_storage, media_pool, args.media)
    timeline = create_or_update_timeline(project, media_pool, args.timeline, clips, args.append_existing)
    print(f"Timeline ready: {timeline.GetName()}")

    if args.render_dir:
        status = render_current_timeline(resolve, project, args.render_dir, args.render_name, args.render_preset)
        print(f"Render status: {status}")

    if not project_manager.SaveProject():
        raise RuntimeError("Resolve failed to save the project")
    print("Project saved")


if __name__ == "__main__":
    main()
