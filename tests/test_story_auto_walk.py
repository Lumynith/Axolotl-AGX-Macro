"""Auto walk uses a recording named after the Story map, before Start Game."""
import json
import threading
from unittest.mock import MagicMock

import pytest

from core import paths as walk_paths
from core.runner import MacroRunner

AUTO = {"type": "walk_path", "mode": "auto", "pathName": ""}


@pytest.fixture
def walked(monkeypatch, tmp_path):
    for name in ("Kassen", "Other", "Nazarick", "Nazarick Act2"):
        (tmp_path / f"{name}.json").write_text(
            json.dumps({"name": name, "events": [{"t": 0, "key": name, "state": "down"}]}))
    monkeypatch.setattr(walk_paths, "PATHS_DIR", str(tmp_path))
    monkeypatch.setattr(walk_paths, "DEFAULT_PATHS_DIR", str(tmp_path / "none"))
    calls = []
    monkeypatch.setattr(walk_paths, "replay_events",
                        lambda events, *_a, **_k: calls.append(events[0]["key"]))
    return calls


def _runner():
    runner = MacroRunner(MagicMock(), MagicMock(), lambda _msg: None)
    runner._set_status = lambda **_k: None
    return runner


@pytest.mark.parametrize("task, defaults, block, first, expected", [
    ({"mode": "story", "map": "Kassen"}, {}, AUTO, True, ["Kassen"]),
    ({"mode": "story", "map": "Kassen"}, {}, AUTO, False, []),
    ({"mode": "story", "map": "Kassen"}, {"Kassen": "Other"}, AUTO, True, ["Other"]),
    ({"mode": "story", "map": "Kassen"}, {}, {**AUTO, "mode": "custom", "pathName": "Other"}, True, ["Other"]),
    ({"mode": "story", "map": "City Z"}, {}, AUTO, True, []),
    ({"mode": "raid", "map": "Kassen", "stage": "1"}, {}, AUTO, True, ["Kassen"]),
    ({"mode": "raid", "map": "Nazarick", "stage": "2"}, {}, AUTO, True, ["Nazarick Act2"]),
    ({"mode": "raid", "map": "Nazarick", "stage": "1"}, {}, AUTO, True, ["Nazarick"]),
    ({"mode": "raid", "map": "City Z", "stage": "1"}, {}, AUTO, True, []),
    ({"mode": "elemental_rift", "map": "Kassen", "stage": "-"}, {}, AUTO, True, []),
])
def test_which_path_is_walked(walked, task, defaults, block, first, expected):
    _runner()._run_walk_path_block(1, threading.Event(), task, defaults, block, first)
    assert walked == expected


def test_walk_happens_before_start_game_even_without_a_macro(walked):
    runner = _runner()
    runner._start_game_or_reset_via_settings = lambda *_a: True
    runner._checkpoint = lambda _stop: False
    runner._run_prestart = lambda hwnd, stop, task, defaults, first: (
        runner._run_prestart_blocks(hwnd, stop, task, first, defaults) or True)
    runner._wait_out_start_game_warning = lambda *_a: None

    class StartReached(Exception):
        pass

    def start(*_args):
        assert walked == ["Kassen"]
        raise StartReached

    runner._find_start_game_button = start
    with pytest.raises(StartReached):
        runner._play_one_match(1, threading.Event(), {"mode": "story", "map": "Kassen", "macro": ""}, {})
