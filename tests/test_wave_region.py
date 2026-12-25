"""Wait for Wave's HUD crop, and what it does when the counter is unreadable."""
from unittest.mock import MagicMock

import numpy as np

from core import runner_blocks, wave as wave_module
from core.runner import MacroRunner
from core.runner_constants import WAVE_REGION


def test_wait_for_wave_keeps_waiting_when_the_counter_is_unreadable(monkeypatch):
    """An unreadable badge is a detection problem worth surfacing, so the
    block must not release on it."""
    runner = MacroRunner(MagicMock(), MagicMock(), MagicMock())
    runner._log = lambda *_a, **_k: None
    runner._checkpoint = lambda _stop: False
    runner._battle_block_state = {}
    captured = []
    # A real ndarray: the tick checks image.size before parsing.
    frame = np.zeros((61, 104, 3), dtype=np.uint8)
    monkeypatch.setattr(runner_blocks.vision, "capture_window_region_bgr",
                        lambda _hwnd, region: captured.append(region) or frame)
    monkeypatch.setattr(wave_module, "read_wave", lambda _img: (None, None))

    assert runner._run_wait_wave_tick(123, {"params": {"wave": 4}}, 1) is False
    assert captured == [WAVE_REGION]
