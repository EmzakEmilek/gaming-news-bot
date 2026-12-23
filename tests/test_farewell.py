import sys
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

import bot.farewell as farewell
import bot.hosting
import bot.instagram
import bot.post as post_mod
from bot.common import ROOT, load_state, save_state

TZ = ZoneInfo("Europe/Bratislava")


class FakeIG:
    media: list = []
    published: list = []
    fail = False

    def recent_media(self, limit=20):
        return self.media

    def publish(self, urls, caption, ai_label=False, alt_texts=None):
        if FakeIG.fail:
            raise RuntimeError("výpadok")
        FakeIG.published.append((urls, caption, alt_texts))
        return {"id": "99", "permalink": "https://ig/p/99"}


@pytest.fixture
def run(monkeypatch):
    """Spustí celý main() v danom čase. Zber správ ani písanie sa nesmú ani dotknúť."""
    FakeIG.media, FakeIG.published, FakeIG.fail = [], [], False
    monkeypatch.setattr(bot.instagram, "Instagram", FakeIG)
    monkeypatch.setattr(bot.hosting, "upload", lambda files, run_id: [f"https://x/{f.name}" for f in files])
    news = []
    monkeypatch.setattr(post_mod, "collect", lambda *a: news.append(1) or [])
    monkeypatch.setattr(post_mod, "make_post", lambda *a: None)
    monkeypatch.setattr(post_mod.concepts, "scheduled", lambda *a: None)

    def _run(day, hour, *args, event="workflow_dispatch", minute=30):
        monkeypatch.setenv("GITHUB_EVENT_NAME", event)
        monkeypatch.setattr(post_mod, "now_local", lambda: datetime(2026, 12, day, hour, minute, tzinfo=TZ))
        monkeypatch.setattr(sys, "argv", ["post", *args])
        news.clear()
        post_mod.main()
        return len(news)
    return _run


def test_due_from_configured_slot(cfg):
    assert not farewell.is_due(cfg, "2026-12-22", "vecer")
    for day, slot in (("2026-12-23", "rano"), ("2026-12-23", "vecer"), ("2026-12-24", "rano")):
        assert farewell.is_due(cfg, day, slot)
    evening = {"farewell": {**cfg["farewell"], "slot": "vecer"}}
    assert not farewell.is_due(evening, "2026-12-23", "rano") and farewell.is_due(evening, "2026-12-23", "vecer")
    assert not farewell.is_due({}, "2027-01-01", "rano")


def test_config_is_ready(cfg):
    from PIL import Image
    with Image.open(ROOT / cfg["farewell"]["image"]) as im:
        assert im.format == "JPEG" and im.size == (1080, 1350)
    assert "Plne autonómne, bez ľudského zásahu." in cfg["farewell"]["caption"] and "bez ľudského zásahu" in farewell.ALT and len(farewell.ALT) < 1000


def test_published_once_and_no_news_after(run):
    assert run(22, 18) > 0                      # deň predtým ešte bežné správy
    save_state("posted", [{"date": "2026-12-23", "slot": "rano", "at": "2026-12-23T10:34:00+00:00", "story": "s"}])
    assert run(23, 12) == 0 and len(FakeIG.published) == 1
    urls, caption, alts = FakeIG.published[0]
    assert urls == ["https://x/rozlucka.jpg"] and "ďakujeme" in caption and len(alts) == 1
    assert load_state("posted", [])[-1]["concept"] == "farewell"
    for args in ((), ("--force",)):
        assert run(23, 18, *args, event="schedule", minute=40) == 0 and run(24, 11, *args) == 0
    assert len(FakeIG.published) == 1


def test_early_backup_cron_does_nothing(run):
    assert run(23, 17, event="schedule", minute=40) == 0 and not FakeIG.published


def test_failure_is_retried_without_news(run):
    FakeIG.fail = True
    with pytest.raises(RuntimeError):
        run(23, 18)
    assert not load_state("posted", [])
    FakeIG.fail = False
    assert run(23, 18, event="schedule", minute=40) == 0 and len(FakeIG.published) == 1


def test_no_duplicate_when_state_was_not_saved(run, cfg):
    FakeIG.media = [{"id": "77", "caption": cfg["farewell"]["caption"].strip(), "permalink": "https://ig/p/77"}]
    assert run(23, 18) == 0 and not FakeIG.published and load_state("posted", [])[-1]["media_id"] == "77"


def test_dry_run_publishes_nothing_and_odd_leftovers_are_ignored(run):
    save_state("pending", {"date": "2026-12-23", "slot": "vecer", "at": "x", "post": {"headline": "stará správa"}})
    assert run(23, 18, "--dry-run") == 0 and not FakeIG.published and not load_state("posted", [])
    assert run(23, 18) == 0 and len(FakeIG.published) == 1
