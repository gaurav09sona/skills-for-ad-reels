#!/usr/bin/env python3
"""
generate_xml.py -- Standalone XMEML generator for Premiere Pro highlight reels.

Usage:
    python3 generate_xml.py --config config.json

Input JSON format:
{
    "filename":      "MyVideo (4K).mp4",
    "path":          "C:\\Users\\User\\Downloads\\MyVideo (4K).mp4",
    "fps":           25,
    "width":         3840,
    "height":        2160,
    "source_frames": 46293,
    "output":        "MyVideo (4K)_highlights.xml",
    "soundbites": [
        {"in": "00:03:08:05", "out": "00:03:18:21"},
        {"in": "00:05:27:15", "out": "00:05:58:00"}
    ]
}

No external template file required -- XML structure is generated programmatically.
pathurl: spaces encoded as %20, parentheses left literal (confirmed working).
"""

import re, json, sys, argparse, uuid
from pathlib import Path

TICK_RATE = 254_016_000_000  # ticks per second
VIDEO_TIME_FORMAT = {24: 100, 25: 101, 30: 102, 50: 103, 60: 105}


def path_to_url(windows_path: str) -> str:
    p = windows_path.replace("\\", "/")
    if len(p) < 2 or p[1] != ":":
        raise ValueError(f"Expected Windows path with drive letter: {windows_path!r}")
    drive, rest = p[0], p[2:]
    rest = rest.replace(" ", "%20")
    return f"file://localhost/{drive}%3a{rest}"


def tc_to_frames(tc: str, fps: int) -> int:
    hh, mm, ss, ff = map(int, tc.split(":"))
    return hh * 3600 * fps + mm * 60 * fps + ss * fps + ff


def frames_to_ticks(frames: int, fps: int) -> int:
    return frames * (TICK_RATE // fps)


# -- XML building blocks -------------------------------------------------------

def _i(level):
    """Return indentation string for given nesting level."""
    return '\t' * level


def _rate(fps, level):
    i = _i(level)
    return (f'{i}<rate>\n'
            f'{i}\t<timebase>{fps}</timebase>\n'
            f'{i}\t<ntsc>FALSE</ntsc>\n'
            f'{i}</rate>')


def _logging(level):
    i = _i(level)
    return (f'{i}<logginginfo>\n'
            f'{i}\t<description></description>\n'
            f'{i}\t<scene></scene>\n'
            f'{i}\t<shottake></shottake>\n'
            f'{i}\t<lognote></lognote>\n'
            f'{i}\t<good></good>\n'
            f'{i}\t<originalvideofilename></originalvideofilename>\n'
            f'{i}\t<originalaudiofilename></originalaudiofilename>\n'
            f'{i}</logginginfo>')


def _colorinfo(level):
    i = _i(level)
    return (f'{i}<colorinfo>\n'
            f'{i}\t<lut></lut>\n'
            f'{i}\t<lut1></lut1>\n'
            f'{i}\t<asc_sop></asc_sop>\n'
            f'{i}\t<asc_sat></asc_sat>\n'
            f'{i}\t<lut2></lut2>\n'
            f'{i}</colorinfo>')


def _links(v_id, a1_id, a2_id, seg, level):
    i = _i(level)
    return (f'{i}<link>\n'
            f'{i}\t<linkclipref>clipitem-{v_id}</linkclipref>\n'
            f'{i}\t<mediatype>video</mediatype>\n'
            f'{i}\t<trackindex>1</trackindex>\n'
            f'{i}\t<clipindex>{seg}</clipindex>\n'
            f'{i}</link>\n'
            f'{i}<link>\n'
            f'{i}\t<linkclipref>clipitem-{a1_id}</linkclipref>\n'
            f'{i}\t<mediatype>audio</mediatype>\n'
            f'{i}\t<trackindex>1</trackindex>\n'
            f'{i}\t<clipindex>{seg}</clipindex>\n'
            f'{i}\t<groupindex>1</groupindex>\n'
            f'{i}</link>\n'
            f'{i}<link>\n'
            f'{i}\t<linkclipref>clipitem-{a2_id}</linkclipref>\n'
            f'{i}\t<mediatype>audio</mediatype>\n'
            f'{i}\t<trackindex>2</trackindex>\n'
            f'{i}\t<clipindex>{seg}</clipindex>\n'
            f'{i}\t<groupindex>1</groupindex>\n'
            f'{i}</link>')


def _clip_tail(level):
    """Shared logging/color/labels block at the end of each sequence clipitem."""
    i = _i(level)
    return (f'{_logging(level)}\n'
            f'{_colorinfo(level)}\n'
            f'{i}<labels>\n'
            f'{i}\t<label2>Iris</label2>\n'
            f'{i}</labels>')


def _video_clipitem(cid, filename, src_frames, fps, start, end,
                    in_f, out_f, ti, to_, v_id, a1_id, a2_id, seg):
    i = _i(7)
    return (f'{i}<clipitem id="clipitem-{cid}">\n'
            f'{i}\t<masterclipid>masterclip-1</masterclipid>\n'
            f'{i}\t<name>{filename}</name>\n'
            f'{i}\t<enabled>TRUE</enabled>\n'
            f'{i}\t<duration>{src_frames}</duration>\n'
            f'{_rate(fps, 8)}\n'
            f'{i}\t<start>{start}</start>\n'
            f'{i}\t<end>{end}</end>\n'
            f'{i}\t<in>{in_f}</in>\n'
            f'{i}\t<out>{out_f}</out>\n'
            f'{i}\t<pproTicksIn>{ti}</pproTicksIn>\n'
            f'{i}\t<pproTicksOut>{to_}</pproTicksOut>\n'
            f'{i}\t<alphatype>none</alphatype>\n'
            f'{i}\t<file id="file-1"/>\n'
            f'{_links(v_id, a1_id, a2_id, seg, 8)}\n'
            f'{_clip_tail(8)}\n'
            f'{i}</clipitem>')


def _audio_clipitem(cid, filename, src_frames, fps, start, end,
                    in_f, out_f, ti, to_, track_idx, v_id, a1_id, a2_id, seg):
    i = _i(7)
    return (f'{i}<clipitem id="clipitem-{cid}" premiereChannelType="stereo">\n'
            f'{i}\t<masterclipid>masterclip-1</masterclipid>\n'
            f'{i}\t<name>{filename}</name>\n'
            f'{i}\t<enabled>TRUE</enabled>\n'
            f'{i}\t<duration>{src_frames}</duration>\n'
            f'{_rate(fps, 8)}\n'
            f'{i}\t<start>{start}</start>\n'
            f'{i}\t<end>{end}</end>\n'
            f'{i}\t<in>{in_f}</in>\n'
            f'{i}\t<out>{out_f}</out>\n'
            f'{i}\t<pproTicksIn>{ti}</pproTicksIn>\n'
            f'{i}\t<pproTicksOut>{to_}</pproTicksOut>\n'
            f'{i}\t<file id="file-1"/>\n'
            f'{i}\t<sourcetrack>\n'
            f'{i}\t\t<mediatype>audio</mediatype>\n'
            f'{i}\t\t<trackindex>{track_idx}</trackindex>\n'
            f'{i}\t</sourcetrack>\n'
            f'{_links(v_id, a1_id, a2_id, seg, 8)}\n'
            f'{_clip_tail(8)}\n'
            f'{i}</clipitem>')


_AUDIO_TRACK_ATTRS = (
    'TL.SQTrackAudioKeyframeStyle="0" TL.SQTrackShy="0" '
    'TL.SQTrackExpandedHeight="41" TL.SQTrackExpanded="0" '
    'MZ.TrackTargeted="1" PannerCurrentValue="0.5" '
    'PannerIsInverted="true" '
    'PannerStartKeyframe="-91445760000000000,0.5,0,0,0,0,0,0" '
    'PannerName="Balance" currentExplodedTrackIndex="{ei}" '
    'totalExplodedTrackCount="2" premiereTrackType="Stereo"')


def _empty_audio_track(exploded_idx, out_ch):
    attrs = _AUDIO_TRACK_ATTRS.format(ei=exploded_idx)
    i = _i(6)
    return (f'{i}<track {attrs}>\n'
            f'{i}\t<enabled>TRUE</enabled>\n'
            f'{i}\t<locked>FALSE</locked>\n'
            f'{i}\t<outputchannelindex>{out_ch}</outputchannelindex>\n'
            f'{i}</track>')


# -- Main generation -----------------------------------------------------------

def generate_xml(config: dict):
    for k in ["filename", "path", "fps", "source_frames", "soundbites"]:
        if k not in config:
            raise ValueError(f"Missing config key: {k!r}")

    filename      = config["filename"]
    fps           = int(config["fps"])
    source_frames = int(config["source_frames"])
    soundbites    = config["soundbites"]
    width         = int(config.get("width", 1920))
    height        = int(config.get("height", 1080))
    output_path   = config.get("output", filename.replace(".mp4", " Highlights.xml"))
    seq_name      = filename.replace(".mp4", " Highlights")
    pathurl       = path_to_url(config["path"])
    vtf           = VIDEO_TIME_FORMAT.get(fps, 101)
    clip_uuid     = str(uuid.uuid4())
    seq_uuid      = str(uuid.uuid4())

    # Calculate segments
    N, tl = len(soundbites), 0
    rows = []
    for idx, sb in enumerate(soundbites, 1):
        in_f  = tc_to_frames(sb["in"], fps)
        out_f = tc_to_frames(sb["out"], fps)
        if out_f <= in_f:
            raise ValueError(f"Soundbite {idx}: out must be after in")
        ti  = frames_to_ticks(in_f, fps)
        to_ = frames_to_ticks(out_f, fps)
        rows.append((idx, in_f, out_f, tl, tl + (out_f - in_f), ti, to_))
        tl += out_f - in_f
    seq_dur       = tl
    seq_dur_ticks = frames_to_ticks(seq_dur, fps)

    # Build clipitems: master=1-3, video=4..3+N, audio1=3+N+1..3+2N, audio2=3+2N+1..3+3N
    v_clips, a1_clips, a2_clips = [], [], []
    for seg, in_f, out_f, tl_s, tl_e, ti, to_ in rows:
        v  = 3 + seg
        a1 = 3 + N + seg
        a2 = 3 + 2 * N + seg
        v_clips.append(_video_clipitem(
            v, filename, source_frames, fps, tl_s, tl_e, in_f, out_f, ti, to_, v, a1, a2, seg))
        a1_clips.append(_audio_clipitem(
            a1, filename, source_frames, fps, tl_s, tl_e, in_f, out_f, ti, to_, 1, v, a1, a2, seg))
        a2_clips.append(_audio_clipitem(
            a2, filename, source_frames, fps, tl_s, tl_e, in_f, out_f, ti, to_, 2, v, a1, a2, seg))

    video_clips_str  = '\n'.join(v_clips)
    audio1_clips_str = '\n'.join(a1_clips)
    audio2_clips_str = '\n'.join(a2_clips)
    a1_attrs = _AUDIO_TRACK_ATTRS.format(ei=0)
    a2_attrs = _AUDIO_TRACK_ATTRS.format(ei=1)

    empty_tracks = '\n'.join([
        _empty_audio_track(0, 1), _empty_audio_track(1, 2),
        _empty_audio_track(0, 1), _empty_audio_track(1, 2)])

    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!DOCTYPE xmeml>\n'
        '<xmeml version="4">\n'
        '\t<bin>\n'
        '\t\t<name>Rushes</name>\n'
        '\t\t<labels>\n'
        '\t\t\t<label2>Mango</label2>\n'
        '\t\t</labels>\n'
        '\t\t<children>\n'
        '\t\t\t<clip id="masterclip-1" explodedTracks="true">\n'
        f'\t\t\t\t<uuid>{clip_uuid}</uuid>\n'
        '\t\t\t\t<masterclipid>masterclip-1</masterclipid>\n'
        '\t\t\t\t<ismasterclip>TRUE</ismasterclip>\n'
        f'\t\t\t\t<duration>{source_frames}</duration>\n'
        f'{_rate(fps, 4)}\n'
        f'\t\t\t\t<name>{filename}</name>\n'
        '\t\t\t\t<media>\n'
        '\t\t\t\t\t<video>\n'
        '\t\t\t\t\t\t<track>\n'
        '\t\t\t\t\t\t\t<clipitem id="clipitem-1">\n'
        '\t\t\t\t\t\t\t\t<masterclipid>masterclip-1</masterclipid>\n'
        f'\t\t\t\t\t\t\t\t<name>{filename}</name>\n'
        f'{_rate(fps, 8)}\n'
        '\t\t\t\t\t\t\t\t<alphatype>none</alphatype>\n'
        '\t\t\t\t\t\t\t\t<pixelaspectratio>square</pixelaspectratio>\n'
        '\t\t\t\t\t\t\t\t<anamorphic>FALSE</anamorphic>\n'
        '\t\t\t\t\t\t\t\t<file id="file-1">\n'
        f'\t\t\t\t\t\t\t\t\t<name>{filename}</name>\n'
        f'\t\t\t\t\t\t\t\t\t<pathurl>{pathurl}</pathurl>\n'
        f'{_rate(fps, 9)}\n'
        f'\t\t\t\t\t\t\t\t\t<duration>{source_frames}</duration>\n'
        '\t\t\t\t\t\t\t\t\t<timecode>\n'
        f'{_rate(fps, 10)}\n'
        '\t\t\t\t\t\t\t\t\t\t<string>00:00:00:00</string>\n'
        '\t\t\t\t\t\t\t\t\t\t<frame>0</frame>\n'
        '\t\t\t\t\t\t\t\t\t\t<displayformat>NDF</displayformat>\n'
        '\t\t\t\t\t\t\t\t\t</timecode>\n'
        '\t\t\t\t\t\t\t\t\t<media>\n'
        '\t\t\t\t\t\t\t\t\t\t<video>\n'
        '\t\t\t\t\t\t\t\t\t\t\t<samplecharacteristics>\n'
        f'{_rate(fps, 12)}\n'
        f'\t\t\t\t\t\t\t\t\t\t\t\t<width>{width}</width>\n'
        f'\t\t\t\t\t\t\t\t\t\t\t\t<height>{height}</height>\n'
        '\t\t\t\t\t\t\t\t\t\t\t\t<anamorphic>FALSE</anamorphic>\n'
        '\t\t\t\t\t\t\t\t\t\t\t\t<pixelaspectratio>square</pixelaspectratio>\n'
        '\t\t\t\t\t\t\t\t\t\t\t\t<fielddominance>none</fielddominance>\n'
        '\t\t\t\t\t\t\t\t\t\t\t</samplecharacteristics>\n'
        '\t\t\t\t\t\t\t\t\t\t</video>\n'
        '\t\t\t\t\t\t\t\t\t\t<audio>\n'
        '\t\t\t\t\t\t\t\t\t\t\t<samplecharacteristics>\n'
        '\t\t\t\t\t\t\t\t\t\t\t\t<depth>16</depth>\n'
        '\t\t\t\t\t\t\t\t\t\t\t\t<samplerate>48000</samplerate>\n'
        '\t\t\t\t\t\t\t\t\t\t\t</samplecharacteristics>\n'
        '\t\t\t\t\t\t\t\t\t\t\t<channelcount>2</channelcount>\n'
        '\t\t\t\t\t\t\t\t\t\t</audio>\n'
        '\t\t\t\t\t\t\t\t\t</media>\n'
        '\t\t\t\t\t\t\t\t</file>\n'
        f'{_links(1, 2, 3, 1, 8)}\n'
        '\t\t\t\t\t\t\t</clipitem>\n'
        '\t\t\t\t\t\t</track>\n'
        '\t\t\t\t\t</video>\n'
        '\t\t\t\t\t<audio>\n'
        '\t\t\t\t\t\t<track>\n'
        '\t\t\t\t\t\t\t<clipitem id="clipitem-2">\n'
        '\t\t\t\t\t\t\t\t<masterclipid>masterclip-1</masterclipid>\n'
        f'\t\t\t\t\t\t\t\t<name>{filename}</name>\n'
        f'{_rate(fps, 8)}\n'
        '\t\t\t\t\t\t\t\t<file id="file-1"/>\n'
        '\t\t\t\t\t\t\t\t<sourcetrack>\n'
        '\t\t\t\t\t\t\t\t\t<mediatype>audio</mediatype>\n'
        '\t\t\t\t\t\t\t\t\t<trackindex>1</trackindex>\n'
        '\t\t\t\t\t\t\t\t</sourcetrack>\n'
        f'{_links(1, 2, 3, 1, 8)}\n'
        '\t\t\t\t\t\t\t</clipitem>\n'
        '\t\t\t\t\t\t</track>\n'
        '\t\t\t\t\t\t<track>\n'
        '\t\t\t\t\t\t\t<clipitem id="clipitem-3">\n'
        '\t\t\t\t\t\t\t\t<masterclipid>masterclip-1</masterclipid>\n'
        f'\t\t\t\t\t\t\t\t<name>{filename}</name>\n'
        f'{_rate(fps, 8)}\n'
        '\t\t\t\t\t\t\t\t<file id="file-1"/>\n'
        '\t\t\t\t\t\t\t\t<sourcetrack>\n'
        '\t\t\t\t\t\t\t\t\t<mediatype>audio</mediatype>\n'
        '\t\t\t\t\t\t\t\t\t<trackindex>2</trackindex>\n'
        '\t\t\t\t\t\t\t\t</sourcetrack>\n'
        f'{_links(1, 2, 3, 1, 8)}\n'
        '\t\t\t\t\t\t\t</clipitem>\n'
        '\t\t\t\t\t\t</track>\n'
        '\t\t\t\t\t</audio>\n'
        '\t\t\t\t</media>\n'
        f'{_logging(4)}\n'
        f'{_colorinfo(4)}\n'
        '\t\t\t\t<labels>\n'
        '\t\t\t\t\t<label2>Iris</label2>\n'
        '\t\t\t\t</labels>\n'
        '\t\t\t</clip>\n'
        f'\t\t\t<sequence id="sequence-1" TL.SQAudioVisibleBase="0" TL.SQVideoVisibleBase="0" TL.SQVisibleBaseTime="0" TL.SQAVDividerPosition="0.5" TL.SQHideShyTracks="0" TL.SQHeaderWidth="204" Monitor.ProgramZoomOut="{seq_dur_ticks}" Monitor.ProgramZoomIn="0" TL.SQTimePerPixel="0.47076036866359444" MZ.EditLine="0" MZ.Sequence.PreviewFrameSizeHeight="{height}" MZ.Sequence.PreviewFrameSizeWidth="{width}" MZ.Sequence.AudioTimeDisplayFormat="200" MZ.Sequence.PreviewRenderingClassID="1061109567" MZ.Sequence.PreviewRenderingPresetCodec="1634755443" MZ.Sequence.PreviewRenderingPresetPath="EncoderPresets\\SequencePreview\\9678af98-a7b7-4bdb-b477-7ac9c8df4a4e\\QuickTime.epr" MZ.Sequence.PreviewUseMaxRenderQuality="false" MZ.Sequence.PreviewUseMaxBitDepth="false" MZ.Sequence.EditingModeGUID="9678af98-a7b7-4bdb-b477-7ac9c8df4a4e" MZ.Sequence.VideoTimeDisplayFormat="{vtf}" MZ.WorkOutPoint="{seq_dur_ticks}" MZ.WorkInPoint="0" explodedTracks="true">\n'
        f'\t\t\t\t<uuid>{seq_uuid}</uuid>\n'
        f'\t\t\t\t<duration>{seq_dur}</duration>\n'
        f'{_rate(fps, 4)}\n'
        f'\t\t\t\t<name>{seq_name}</name>\n'
        '\t\t\t\t<media>\n'
        '\t\t\t\t\t<video>\n'
        '\t\t\t\t\t\t<format>\n'
        '\t\t\t\t\t\t\t<samplecharacteristics>\n'
        f'{_rate(fps, 8)}\n'
        '\t\t\t\t\t\t\t\t<codec>\n'
        '\t\t\t\t\t\t\t\t\t<name>Apple ProRes 422</name>\n'
        '\t\t\t\t\t\t\t\t\t<appspecificdata>\n'
        '\t\t\t\t\t\t\t\t\t\t<appname>Final Cut Pro</appname>\n'
        '\t\t\t\t\t\t\t\t\t\t<appmanufacturer>Apple Inc.</appmanufacturer>\n'
        '\t\t\t\t\t\t\t\t\t\t<appversion>7.0</appversion>\n'
        '\t\t\t\t\t\t\t\t\t\t<data>\n'
        '\t\t\t\t\t\t\t\t\t\t\t<qtcodec>\n'
        '\t\t\t\t\t\t\t\t\t\t\t\t<codecname>Apple ProRes 422</codecname>\n'
        '\t\t\t\t\t\t\t\t\t\t\t\t<codectypename>Apple ProRes 422</codectypename>\n'
        '\t\t\t\t\t\t\t\t\t\t\t\t<codectypecode>apcn</codectypecode>\n'
        '\t\t\t\t\t\t\t\t\t\t\t\t<codecvendorcode>appl</codecvendorcode>\n'
        '\t\t\t\t\t\t\t\t\t\t\t\t<spatialquality>1024</spatialquality>\n'
        '\t\t\t\t\t\t\t\t\t\t\t\t<temporalquality>0</temporalquality>\n'
        '\t\t\t\t\t\t\t\t\t\t\t\t<keyframerate>0</keyframerate>\n'
        '\t\t\t\t\t\t\t\t\t\t\t\t<datarate>0</datarate>\n'
        '\t\t\t\t\t\t\t\t\t\t\t</qtcodec>\n'
        '\t\t\t\t\t\t\t\t\t\t</data>\n'
        '\t\t\t\t\t\t\t\t\t</appspecificdata>\n'
        '\t\t\t\t\t\t\t\t</codec>\n'
        f'\t\t\t\t\t\t\t\t<width>{width}</width>\n'
        f'\t\t\t\t\t\t\t\t<height>{height}</height>\n'
        '\t\t\t\t\t\t\t\t<anamorphic>FALSE</anamorphic>\n'
        '\t\t\t\t\t\t\t\t<pixelaspectratio>square</pixelaspectratio>\n'
        '\t\t\t\t\t\t\t\t<fielddominance>none</fielddominance>\n'
        '\t\t\t\t\t\t\t\t<colordepth>24</colordepth>\n'
        '\t\t\t\t\t\t\t</samplecharacteristics>\n'
        '\t\t\t\t\t\t</format>\n'
        '\t\t\t\t\t\t<track TL.SQTrackShy="0" TL.SQTrackExpandedHeight="41" TL.SQTrackExpanded="0" MZ.TrackTargeted="1">\n'
        f'{video_clips_str}\n'
        '\t\t\t\t\t\t\t<enabled>TRUE</enabled>\n'
        '\t\t\t\t\t\t\t<locked>FALSE</locked>\n'
        '\t\t\t\t\t\t</track>\n'
        '\t\t\t\t\t\t<track TL.SQTrackShy="0" TL.SQTrackExpandedHeight="41" TL.SQTrackExpanded="0" MZ.TrackTargeted="0">\n'
        '\t\t\t\t\t\t\t<enabled>TRUE</enabled>\n'
        '\t\t\t\t\t\t\t<locked>FALSE</locked>\n'
        '\t\t\t\t\t\t</track>\n'
        '\t\t\t\t\t\t<track TL.SQTrackShy="0" TL.SQTrackExpandedHeight="41" TL.SQTrackExpanded="0" MZ.TrackTargeted="0">\n'
        '\t\t\t\t\t\t\t<enabled>TRUE</enabled>\n'
        '\t\t\t\t\t\t\t<locked>FALSE</locked>\n'
        '\t\t\t\t\t\t</track>\n'
        '\t\t\t\t\t</video>\n'
        '\t\t\t\t\t<audio>\n'
        '\t\t\t\t\t\t<numOutputChannels>2</numOutputChannels>\n'
        '\t\t\t\t\t\t<format>\n'
        '\t\t\t\t\t\t\t<samplecharacteristics>\n'
        '\t\t\t\t\t\t\t\t<depth>16</depth>\n'
        '\t\t\t\t\t\t\t\t<samplerate>48000</samplerate>\n'
        '\t\t\t\t\t\t\t</samplecharacteristics>\n'
        '\t\t\t\t\t\t</format>\n'
        '\t\t\t\t\t\t<outputs>\n'
        '\t\t\t\t\t\t\t<group>\n'
        '\t\t\t\t\t\t\t\t<index>1</index>\n'
        '\t\t\t\t\t\t\t\t<numchannels>1</numchannels>\n'
        '\t\t\t\t\t\t\t\t<downmix>0</downmix>\n'
        '\t\t\t\t\t\t\t\t<channel>\n'
        '\t\t\t\t\t\t\t\t\t<index>1</index>\n'
        '\t\t\t\t\t\t\t\t</channel>\n'
        '\t\t\t\t\t\t\t</group>\n'
        '\t\t\t\t\t\t\t<group>\n'
        '\t\t\t\t\t\t\t\t<index>2</index>\n'
        '\t\t\t\t\t\t\t\t<numchannels>1</numchannels>\n'
        '\t\t\t\t\t\t\t\t<downmix>0</downmix>\n'
        '\t\t\t\t\t\t\t\t<channel>\n'
        '\t\t\t\t\t\t\t\t\t<index>2</index>\n'
        '\t\t\t\t\t\t\t\t</channel>\n'
        '\t\t\t\t\t\t\t</group>\n'
        '\t\t\t\t\t\t</outputs>\n'
        f'\t\t\t\t\t\t<track {a1_attrs}>\n'
        f'{audio1_clips_str}\n'
        '\t\t\t\t\t\t\t<enabled>TRUE</enabled>\n'
        '\t\t\t\t\t\t\t<locked>FALSE</locked>\n'
        '\t\t\t\t\t\t\t<outputchannelindex>1</outputchannelindex>\n'
        '\t\t\t\t\t\t</track>\n'
        f'\t\t\t\t\t\t<track {a2_attrs}>\n'
        f'{audio2_clips_str}\n'
        '\t\t\t\t\t\t\t<enabled>TRUE</enabled>\n'
        '\t\t\t\t\t\t\t<locked>FALSE</locked>\n'
        '\t\t\t\t\t\t\t<outputchannelindex>2</outputchannelindex>\n'
        '\t\t\t\t\t\t</track>\n'
        f'{empty_tracks}\n'
        '\t\t\t\t\t</audio>\n'
        '\t\t\t\t</media>\n'
        '\t\t\t\t<timecode>\n'
        f'{_rate(fps, 5)}\n'
        '\t\t\t\t\t<string>00:00:00:00</string>\n'
        '\t\t\t\t\t<frame>0</frame>\n'
        '\t\t\t\t\t<displayformat>NDF</displayformat>\n'
        '\t\t\t\t</timecode>\n'
        '\t\t\t\t<labels>\n'
        '\t\t\t\t\t<label2>Forest</label2>\n'
        '\t\t\t\t</labels>\n'
        f'{_logging(4)}\n'
        '\t\t\t</sequence>\n'
        '\t\t</children>\n'
        '\t</bin>\n'
        '</xmeml>\n'
    )

    return xml.encode('utf-8'), seq_dur, output_path


def validate(raw: bytes, N: int, seq_dur: int) -> list:
    errors = []
    n_clips = len(re.findall(rb'<clipitem id=', raw))
    if n_clips != N * 3 + 3:
        errors.append(f"Clipitem count: got {n_clips}, expected {N*3+3}")
    if str(seq_dur).encode() not in raw:
        errors.append(f"Sequence duration {seq_dur} not found")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Generate Premiere Pro XMEML highlight reel")
    parser.add_argument("--config", required=True, help="Path to JSON config file")
    args = parser.parse_args()

    with open(args.config, encoding="utf-8") as f:
        config = json.load(f)

    print("Generating XML...")
    raw, seq_dur, output_path = generate_xml(config)

    errors = validate(raw, len(config["soundbites"]), seq_dur)
    if errors:
        print("FAIL -- Validation errors:")
        for e in errors:
            print(f"  {e}")
        sys.exit(1)

    Path(output_path).write_bytes(raw)
    fps = config["fps"]
    N   = len(config["soundbites"])
    print(f"OK -- Written: {output_path}")
    print(f"  Soundbites:        {N}")
    print(f"  Sequence frames:   {seq_dur}  ({seq_dur/fps:.1f}s at {fps}fps)")
    print(f"  Resolution:        {config.get('width',1920)}x{config.get('height',1080)}")
    print(f"  Clipitems:         {N*3} sequence + 3 master")


if __name__ == "__main__":
    main()
