"""rerender-queued can be kept to named videos (Dec 25, 2026: one fixed sequel shouldn't re-upload every queued post)."""

import json
from datetime import datetime, timezone

from anatomy import publish


def test_only_the_named_queued_videos_are_rerendered(monkeypatch, tmp_path):
    path = tmp_path / "history.json"
    path.write_text(json.dumps([{"slot": f"2030-01-0{d}T09:30:00-05:00", "id": i}
                                for d, i in ((1, "posted"), (3, "fmt-types-164"), (4, "fmt-types-165"), (5, "dd-x"))]))
    monkeypatch.setattr(publish, "HISTORY", path)
    now = datetime(2030, 1, 2, tzinfo=timezone.utc)
    ids = lambda: [h["id"] for h in publish.queued(now)]
    monkeypatch.delenv("ONLY", raising=False)
    assert ids() == ["fmt-types-164", "fmt-types-165", "dd-x"]
    monkeypatch.setenv("ONLY", "")  # the box left blank
    assert len(ids()) == 3
    monkeypatch.setenv("ONLY", "fmt-types-164, dd-x")
    assert ids() == ["fmt-types-164", "dd-x"]
    monkeypatch.setenv("ONLY", "posted")  # already out: nothing to change
    assert ids() == []
