"""Place Unit clicks the saved spot itself, slowly enough to register."""
import threading
from unittest.mock import MagicMock

import pytest

from core import runner_blocks, vision
from core.runner import MacroRunner
from core.runner_constants import PLACE_CLICK_HOLD, PLACE_HOVER_SETTLE


def _place(monkeypatch, block, searched=(590, 361)):
    calls = []
    mouse = MagicMock()
    mouse.move_to.side_effect = lambda x, y: calls.append(("move", x, y))
    mouse.shuffle_click.side_effect = lambda x, y, hold: calls.append(("click", x, y, hold))
    runner = MacroRunner(mouse, MagicMock(), lambda _msg: None)
    runner._find_valid_place_spot = lambda *_a: searched
    monkeypatch.setattr(runner_blocks.time, "sleep", lambda s: calls.append(("sleep", s)))
    monkeypatch.setattr(vision, "find_image", lambda *_a, **_k: None)
    monkeypatch.setattr(vision, "wait_for_image", lambda *_a, **_k: {"score": 1.0})
    runner._run_place_unit_block(1, threading.Event(), 100, 200, {
        "type": "place_unit", "hotkey": "3", "params": {"name": "Farm", "x": 632, "y": 345}, **block,
    }, 1, "test", 1)
    return calls, runner._placed_unit_positions[1]


@pytest.mark.parametrize("block", [
    {}, {"retryUntilPlaced": True},
    {"ignoreHighlight": False},  # saved by older versions -- must not re-enable the search
])
def test_clicks_exactly_the_saved_spot_after_hovering(monkeypatch, block):
    calls, placed = _place(monkeypatch, block)
    click = ("click", 732, 545, PLACE_CLICK_HOLD)
    i = calls.index(click)
    assert calls[i - 2:i] == [("move", 732, 545), ("sleep", PLACE_HOVER_SETTLE)]
    assert [c for c in calls if c[0] == "click"] == [click]
    assert placed == (632, 345)


def test_search_tile_is_opt_in(monkeypatch):
    _calls, placed = _place(monkeypatch, {"searchTile": True})
    assert placed == (590, 361)


@pytest.mark.parametrize("phase", ["prestart", "battle"])
@pytest.mark.parametrize("blocked", [None, 531, 500, 613])
def test_repeated_units_are_each_placed_even_after_one_fails(monkeypatch, phase, blocked):
    """A failed spot leaves the phantom up; pressing the hotkey again would then
    cancel it instead of selecting the next unit."""
    blocks = [{"type": "place_unit", "hotkey": "1", "params": {"name": "unit 1", "x": x, "y": 480}}
              for x in (531, 500, 613)]
    keyboard, mouse = MagicMock(), MagicMock()
    runner = MacroRunner(mouse, keyboard, lambda _msg: None)
    runner._dismiss_reward_card_if_found = lambda _hwnd: False
    runner._run_walk_path_block = lambda *_a: None
    monkeypatch.setattr(runner_blocks.time, "sleep", lambda _s: None)
    monkeypatch.setattr(runner_blocks.wm, "get_window_rect_screen", lambda _hwnd: (0, 0, 1152, 756))
    monkeypatch.setattr(vision, "find_image", lambda *_a, **_k: None)
    # The game: a hotkey toggles that unit's phantom, a good click uses it up,
    # and the eye panel (unit_exist) only shows once a unit is really down.
    phantom, placed, eye = [None], [], [False]

    def tap(vk, **_k):
        phantom[0] = None if phantom[0] == chr(vk) else chr(vk)

    def click(x, y, **_k):
        if phantom[0] and x != blocked:
            placed.append((phantom[0], x))
            phantom[0], eye[0] = None, True

    keyboard.tap.side_effect = tap
    mouse.shuffle_click.side_effect = click
    mouse.click.side_effect = lambda *_a, **_k: eye.__setitem__(0, False)
    monkeypatch.setattr(vision, "wait_for_image", lambda *_a, **_k: {"score": 1.0} if eye[0] else None)
    if phase == "prestart":
        from core import templates
        monkeypatch.setattr(templates, "load_template", lambda _n: {"blocks": {"prestart": blocks}})
        runner._run_prestart_blocks(1, threading.Event(), {"macro": "m", "map": "Kassen"})
    else:
        for _ in blocks:
            runner._run_battle_blocks_tick(1, threading.Event(), blocks, True, "m")
    assert placed == [("1", x) for x in (531, 500, 613) if x != blocked]
    assert phantom[0] is None, "left a phantom on the cursor"
    keyboard.key_down.assert_not_called()
