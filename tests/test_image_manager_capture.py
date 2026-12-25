"""Image Manager: capture Roblox -> crop -> saved reference image.

mss only gained ``mss.MSS`` in 10.2, so calling it directly worked in the exe
but failed every capture on a source install with an older mss.
"""
import sys
from types import SimpleNamespace

import cv2
import numpy as np
import pytest

import main
from core import config, mss_manager


@pytest.fixture
def api(monkeypatch, tmp_path):
    mss_manager.close_mss()
    closed = []

    def grab(rect):
        w, h = rect["width"], rect["height"]
        bgra = np.zeros((h, w, 4), np.uint8)
        bgra[100:140, 200:300] = (10, 20, 230, 255)
        return SimpleNamespace(bgra=bgra.tobytes(), rgb=bgra[:, :, 2::-1].tobytes(),
                               size=(w, h), width=w, height=h)

    class FakeCapture:
        def grab(self, rect):
            return grab(rect)

        def close(self):
            closed.append(1)

    # Only the lowercase constructor exists, as in mss 10.1 and earlier.
    monkeypatch.setitem(sys.modules, "mss", SimpleNamespace(mss=FakeCapture))
    monkeypatch.setattr(main.sys, "platform", "win32")
    monkeypatch.setattr(main.constants, "ASSETS_DIR", str(tmp_path))
    for name, value in (("is_window", True), ("is_window_visible", True), ("bring_to_top", None),
                        ("get_window_rect_screen", (0, 0, config.FIXED_WIN_W, config.FIXED_WIN_H))):
        monkeypatch.setattr(main.wm, name, lambda *_a, _v=value: _v, raising=False)
    api = main.Api.__new__(main.Api)
    api.game_hwnd = 1
    api.push_log = lambda *_a: None
    api.closed = closed
    return api


def test_capture_then_crop_saves_the_selected_pixels(api, tmp_path):
    result = api.capture_image_search_screen()
    assert result["ok"], result
    assert api.closed == [1]

    saved = api.save_image_search_crop("ui", "elemental_rift", 200, 100, 100, 40)
    assert saved["ok"], saved
    crop = cv2.imread(str(tmp_path / "ui" / "elemental_rift" / "elemental_rift.png"))
    assert crop.shape == (40, 100, 3)
    assert (crop == (10, 20, 230)).all()
