"""Challenge is locked as "Coming soon" until CHALLENGES_AVAILABLE is flipped."""
import re
from pathlib import Path

import pytest

import main

APP_JS = Path(__file__).resolve().parent.parent / "ui" / "app.js"


def test_ui_and_backend_locks_agree():
    flag = re.search(r"const CHALLENGES_AVAILABLE = (\w+);", APP_JS.read_text(encoding="utf-8")).group(1)
    assert flag == str(main.CHALLENGES_AVAILABLE).lower()


@pytest.mark.parametrize("setter", ["set_challenge_enabled", "set_daily_challenge_enabled"])
def test_locked_challenge_cannot_be_enabled(setter, monkeypatch):
    monkeypatch.setattr(main, "CHALLENGES_AVAILABLE", False)
    writes = []
    monkeypatch.setattr(main.cfg, "update", writes.append)
    assert getattr(main.Api.__new__(main.Api), setter)(True) == {"ok": False, "reason": "coming_soon"}
    assert writes == []


@pytest.mark.parametrize("available", [False, True])
def test_runner_only_gets_challenge_settings_when_unlocked(available, monkeypatch):
    monkeypatch.setattr(main, "CHALLENGES_AVAILABLE", available)
    runner = main.Api().runner
    if available:
        assert runner._get_challenge_settings is not None
    else:
        assert runner._get_challenge_settings is None
        assert runner._challenge_has_ready_stage() is False
        assert runner._run_challenges(1, None, {}, {}, {}) is None
