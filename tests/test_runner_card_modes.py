import re
import threading
from pathlib import Path

import pytest

import core.runner as runner_module
from core.runner import MacroRunner
from core.runner_constants import CARD_ONLY_MODES, GAMEMODE_CARDS, TASK_MODES

APP_JS = Path(__file__).resolve().parent.parent / "ui" / "app.js"


def test_task_builder_offers_exactly_the_modes_the_runner_supports():
    src = APP_JS.read_text(encoding="utf-8")
    block = src[src.index("const TASK_DATA = {"):src.index("let taskCards")]
    entries = re.split(r"^  (?=\w+: \{)", block, flags=re.M)[1:]
    offered = tuple(e.split(":")[0] for e in entries if "comingSoon: true" not in e)
    assert offered == TASK_MODES



class SetupProbe:
    """Real _run_task_setup/_reach_map_selected/_click_gamemode/_enter_selected_stage
    over recorded clicks."""
    _run_task_setup = MacroRunner._run_task_setup
    _reach_map_selected = MacroRunner._reach_map_selected
    _enter_selected_stage = MacroRunner._enter_selected_stage
    _click_gamemode = MacroRunner._click_gamemode

    def __init__(self):
        self.searched = []
        self.confirmed = []
        self.started = 0
        self._mouse = None

    def _log(self, _message):
        pass

    def _set_status(self, **_kwargs):
        pass

    def _checkpoint(self, stop):
        return stop.is_set()

    def _dismiss_party_overlay(self, *_args):
        return True

    def _debug_save(self, *_args):
        return None

    def _find_gamemode_card(self, _hwnd, _stop, names, label):
        self.searched.append((names, label))
        return {"score": 1.0}, names[0]

    def _click_gamemode_target(self, *_args):
        return True

    def _click_and_verify_gone(self, _hwnd, _stop, image, _timeout):
        self.confirmed.append(image)
        return True

    def _click_start_and_wait_teleport(self, *_args):
        self.started += 1
        return True

    def _select_stage(self, *_args):
        raise AssertionError("card-only modes have no stage row")

    def _select_difficulty(self, *_args):
        raise AssertionError("card-only modes have no difficulty")


@pytest.mark.parametrize("mode", CARD_ONLY_MODES)
def test_card_only_mode_goes_from_its_card_straight_to_start(mode, monkeypatch):
    monkeypatch.setattr(runner_module.vision, "find_image", lambda *_a, **_k: {"score": 1.0})
    monkeypatch.setattr(runner_module.time, "sleep", lambda _s: None)

    def no_map_search(*_args, **_kwargs):
        raise AssertionError("card-only modes have no map carousel")

    monkeypatch.setattr(runner_module.stage_select, "find_and_click_map", no_map_search)
    probe = SetupProbe()
    task = {"mode": mode, "map": GAMEMODE_CARDS[mode][1], "stage": "-", "play_mode": "solo"}

    assert probe._run_task_setup(1, threading.Event(), task, mode, task["map"], {}, 3, 8) is True
    assert probe.searched == [((mode,), GAMEMODE_CARDS[mode][1])]
    assert probe.confirmed == ["nav_select_stage"]
    assert probe.started == 1


class MouseProbe:
    def __init__(self):
        self.moves = []

    def move_to(self, x, y):
        self.moves.append((x, y))


class MatchResultProbe:
    def __init__(self):
        self.logs = []
        self.statuses = []
        self.clicked_verify = []
        self.wait_gone = []
        self._mouse = MouseProbe()
        self._coords = {"unit_info_reset_x": 11, "unit_info_reset_y": 22}

    def _log(self, message):
        self.logs.append(message)

    def _note_win_for_crafting(self, *_args):
        return None

    def _release_quick_place_shift(self):
        return None

    def _set_status(self, **kwargs):
        self.statuses.append(kwargs)

    def _capture_result_screenshot(self, _hwnd):
        return None

    def _finish_match_result_background(self, *_args):
        return None

    def _dismiss_reward_card_if_found(self, _hwnd):
        return False

    def _clear_result_obtainment_modal(self, *_args):
        return True

    def _click_and_verify_gone(self, _hwnd, _stop, image, timeout, **_kwargs):
        self.clicked_verify.append((image, timeout))
        return True

    def _wait_for_image_gone(self, _hwnd, names, timeout, _stop):
        self.wait_gone.append((names, timeout))
        return True

    def _click_return_to_lobby_if_found(self, *_args):
        return True



class ImmediateThread:
    def __init__(self, target, args=(), daemon=None, **_kwargs):
        self.target = target
        self.args = args
        self.daemon = daemon

    def start(self):
        self.target(*self.args)


@pytest.mark.parametrize("mode", ["story", "elemental_rift"])
@pytest.mark.parametrize("result", ["win", "loss"])
def test_repeats_use_repeat_stage(mode, result, monkeypatch):
    monkeypatch.setattr(runner_module.threading, "Thread", ImmediateThread)
    monkeypatch.setattr(runner_module.wm, "get_window_rect_screen", lambda _hwnd: (0, 0, 1152, 756))
    monkeypatch.setattr(runner_module.time, "sleep", lambda _s: None)
    probe = MatchResultProbe()
    assert MacroRunner._handle_match_result(
        probe, 123, threading.Event(), {"mode": mode, "map": "Map"}, result, "1m 2s", {}, repeat=True
    ) is True
    assert probe.clicked_verify[0][0] == "repeat_stage"
