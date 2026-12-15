"""
Professional Video Editing Studio - Transition Tests
"""

import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.transitions import TransitionLibrary, TransitionType, TRANSITION_PRESETS


class TestTransitionLibrary:
    """Test TransitionLibrary functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.lib = TransitionLibrary()

    def test_all_transitions_defined(self):
        """Test all transition types have filters."""
        for t in TransitionType:
            assert t in self.lib.transitions

    def test_crossfade_filter(self):
        """Test crossfade filter generation."""
        filter_str = self.lib.get_transition_filter(TransitionType.CROSSFADE, 1.0, 0.0)
        assert "xfade=transition=fade" in filter_str
        assert "duration=1.0" in filter_str

    def test_fade_in_filter(self):
        """Test fade in filter."""
        filter_str = self.lib.get_transition_filter(TransitionType.FADE_IN, 0.5, 2.0)
        assert "fade=type=in" in filter_str
        assert "duration=0.5" in filter_str
        assert "start_time=2.0" in filter_str

    def test_wipe_transitions(self):
        """Test wipe transition filters."""
        for wipe_type in [TransitionType.WIPE_LEFT, TransitionType.WIPE_RIGHT,
                          TransitionType.WIPE_UP, TransitionType.WIPE_DOWN]:
            filter_str = self.lib.get_transition_filter(wipe_type, 1.0, 0.0)
            assert "xfade=transition=wipe" in filter_str

    def test_push_transitions(self):
        """Test push transitions."""
        for push_type in [TransitionType.PUSH_LEFT, TransitionType.PUSH_RIGHT,
                          TransitionType.PUSH_UP, TransitionType.PUSH_DOWN]:
            filter_str = self.lib.get_transition_filter(push_type, 1.0, 0.0)
            assert "xfade=transition=push" in filter_str

    def test_presets_exist(self):
        """Test transition presets exist."""
        expected = ["smooth", "fast_cut", "dramatic", "energetic", "dreamy", "tech", "elegant"]
        for exp in expected:
            assert exp in TRANSITION_PRESETS

    def test_list_transitions(self):
        """Test listing transitions."""
        transitions = self.lib.list_transitions()
        assert len(transitions) == len(TransitionType)
        for t in transitions:
            assert "name" in t
            assert "type" in t
            assert "description" in t


if __name__ == "__main__":
    pytest.main([__file__, "-v"])