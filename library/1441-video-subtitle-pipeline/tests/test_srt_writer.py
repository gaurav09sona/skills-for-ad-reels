from pathlib import Path
from pipeline.srt_writer import seconds_to_srt_time, write_srt


def test_seconds_to_srt_time_zero():
    assert seconds_to_srt_time(0.0) == "00:00:00,000"


def test_seconds_to_srt_time_rounding():
    assert seconds_to_srt_time(90.123) == "00:01:30,123"
    assert seconds_to_srt_time(3661.5) == "01:01:01,500"


def test_write_srt(tmp_path):
    segments = [
        {"start": 0.0, "end": 3.2, "text": "Hello world"},
        {"start": 3.5, "end": 7.1, "text": "This is a test"},
    ]
    out = tmp_path / "test.srt"
    write_srt(segments, out)
    content = out.read_text()
    assert "1\n00:00:00,000 --> 00:00:03,200\nHello world" in content
    assert "2\n00:00:03,500 --> 00:00:07,100\nThis is a test" in content


def test_write_srt_empty(tmp_path):
    out = tmp_path / "empty.srt"
    write_srt([], out)
    assert out.read_text() == ""
