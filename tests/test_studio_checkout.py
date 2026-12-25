"""The render queue fetches a commit it doesn't have yet (a merge made on GitHub) before checking it out."""
import subprocess

from anatomy import studio


def git(where, *args):
    return subprocess.run(["git", "-C", str(where), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                          check=True, capture_output=True, text=True).stdout.strip()


def test_checkout_fetches_a_missing_commit(tmp_path, monkeypatch):
    origin, mac = tmp_path / "origin", tmp_path / "mac"
    origin.mkdir()
    git(origin, "init", "-q")
    (origin / "bank.txt").write_text("old")
    git(origin, "add", "bank.txt")
    git(origin, "commit", "-qm", "old")
    subprocess.run(["git", "clone", "-q", str(origin), str(mac)], check=True)
    (origin / "bank.txt").write_text("fixed")
    git(origin, "commit", "-qam", "fixed")
    commit = git(origin, "rev-parse", "HEAD")
    monkeypatch.setattr(studio, "MAIN_REPO", mac)
    where = studio.checkout(commit)
    try:
        assert (where / "bank.txt").read_text() == "fixed"
    finally:
        studio.drop_checkout(where)
