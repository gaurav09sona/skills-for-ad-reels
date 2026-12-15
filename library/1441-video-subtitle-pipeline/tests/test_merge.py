import json
from pathlib import Path
from pipeline.merge import assign_speaker, group_into_turns, split_long_turn, merge

FIXTURES = Path(__file__).parent / "fixtures"


def test_assign_speaker_clear_overlap():
    word = {"start": 2.0, "end": 3.0}
    diarization = [
        {"speaker": "SPEAKER_00", "start": 0.0, "end": 1.5},
        {"speaker": "SPEAKER_01", "start": 1.5, "end": 5.0},
    ]
    assert assign_speaker(word, diarization) == "SPEAKER_01"


def test_assign_speaker_in_gap_picks_nearest():
    word = {"start": 2.0, "end": 2.5}
    diarization = [
        {"speaker": "SPEAKER_00", "start": 0.0, "end": 1.5},
        {"speaker": "SPEAKER_01", "start": 3.0, "end": 5.0},
    ]
    # word midpoint 2.25; SPEAKER_00 midpoint 0.75 (dist 1.5), SPEAKER_01 midpoint 4.0 (dist 1.75)
    assert assign_speaker(word, diarization) == "SPEAKER_00"


def test_group_into_turns_splits_on_speaker_change():
    words_with_speakers = [
        ({"word": "Hello", "start": 0.0, "end": 0.5}, "SPEAKER_00"),
        ({"word": "world", "start": 0.6, "end": 1.0}, "SPEAKER_00"),
        ({"word": "Hi", "start": 1.2, "end": 1.5}, "SPEAKER_01"),
    ]
    turns = group_into_turns(words_with_speakers)
    assert len(turns) == 2
    assert turns[0]["speaker"] == "SPEAKER_00"
    assert turns[0]["text"] == "Hello world"
    assert turns[1]["speaker"] == "SPEAKER_01"
    assert turns[1]["text"] == "Hi"


def test_split_long_turn_no_split_when_short():
    turn = {
        "speaker": "SPEAKER_00",
        "start": 0.0,
        "end": 10.0,
        "text": "Hello.",
        "words": [{"word": "Hello.", "start": 0.0, "end": 10.0}],
    }
    result = split_long_turn(turn, max_seconds=15.0)
    assert len(result) == 1
    assert result[0]["text"] == "Hello."


def test_split_long_turn_at_sentence_boundary():
    words = [
        {"word": "Hello.", "start": 0.0, "end": 5.0},
        {"word": "World", "start": 5.1, "end": 10.0},
        {"word": "is", "start": 10.1, "end": 12.0},
        {"word": "great.", "start": 12.1, "end": 20.0},
    ]
    turn = {
        "speaker": "SPEAKER_00",
        "start": 0.0,
        "end": 20.0,
        "text": "Hello. World is great.",
        "words": words,
    }
    result = split_long_turn(turn, max_seconds=10.0)
    assert len(result) == 2
    assert result[0]["text"] == "Hello."
    assert result[1]["text"] == "World is great."


def test_merge_integration_with_fixtures():
    asr = json.loads((FIXTURES / "asr_sample.json").read_text())
    diarization = json.loads((FIXTURES / "diarization_sample.json").read_text())
    segments = merge(asr, diarization, max_seconds=15.0)
    assert len(segments) == 2
    assert segments[0]["text"] == "Hello world."
    assert segments[1]["text"] == "Hi there."
    for seg in segments:
        assert "start" in seg
        assert "end" in seg
        assert "text" in seg
        assert "speaker" not in seg
