import copy
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import pytest

from wwmpl import operations
from wwmpl.core import DATA_DIR, DIFF_DIR, PACKAGE_DIR, Journal, OperationError, data_path, expected_names, load_local_manifest
from wwmpl.feed import WwmplFeed
from wwmpl.operations import Engine


EN = expected_names("en")
DE = expected_names("de")
KINDS = ("main", "small", "diff")
OLD_DIFF = b"old LocalData diff"
RAW_PATH = Path("files/build-26886319/podstawowa-en")


def sha(content):
    return hashlib.sha256(content).hexdigest()


@pytest.fixture
def wwmpl(world, server, session):
    originals = {kind: world.original("en", kind) for kind in KINDS}
    latest = {kind: b"current WWMPL " + kind.encode() for kind in KINDS}
    legacy = {kind: b"previous WWMPL " + kind.encode() for kind in KINDS}

    def specs(content, diff):
        return {
            EN[kind]: {"sha256": sha(value), "size": len(value),
                       "original": sha(diff if kind == "diff" else originals[kind])}
            for kind, value in content.items()
        }

    archives = {}
    for edition, label in (("basic", "Podstawowa"), ("extended", "Rozszerzona")):
        target = world.repo / "releases/legacy" / f"WWMPL-2.4-{label}-pliki-gry.zip"
        target.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(target, "w") as archive:
            for kind, value in legacy.items():
                archive.writestr(EN[kind], value)
        archive = target.read_bytes()
        archives[edition] = {
            "edition": edition,
            "version": "legacy",
            "files": specs(legacy, OLD_DIFF),
            "de": {DE[kind]: None if kind == "small" else sha(world.original("de", kind)) for kind in KINDS},
            "archive": {"tag": "legacy", "sha256": sha(archive), "size": len(archive)},
        }

    payload = world.repo / RAW_PATH
    payload.mkdir(parents=True)
    parts = [EN["main"] + ".001", EN["main"] + ".002"]
    (payload / parts[0]).write_bytes(latest["main"][:7])
    (payload / parts[1]).write_bytes(latest["main"][7:])
    for kind in ("small", "diff"):
        (payload / EN[kind]).write_bytes(latest[kind])
    latest_files = specs(latest, originals["diff"])
    latest_files[EN["main"]]["parts"] = parts
    archives["basic"]["en"] = {
        "edition": "basic", "version": "2.4-build-26886319", "rawPath": RAW_PATH.as_posix(),
        "legacyDiffOriginal": sha(OLD_DIFF), "files": latest_files,
    }
    (world.repo / "files/editions.json").write_text(json.dumps({"editions": archives}), encoding="utf-8")
    (world.game / PACKAGE_DIR / EN["diff"]).write_bytes(originals["diff"])
    world.diff("en").parent.mkdir(parents=True)
    world.diff("en").write_bytes(OLD_DIFF)
    world.install_game_files("en", small=True)

    def engine(language="en", variant="story"):
        return Engine(world.game, language, lambda *_: None, base_url=server, session=session, variant=variant,
                      feed=WwmplFeed(server, server + "releases/"))

    def seed_old_installer():
        files = copy.deepcopy(archives["basic"]["files"])
        folder = world.game / DATA_DIR
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "manifest.json").write_text(json.dumps({
            "version": "legacy", "edition": "basic", "files": files,
        }), encoding="utf-8")
        for kind in KINDS:
            value = OLD_DIFF if kind == "diff" else originals[kind]
            backup = folder / "backup" / sha(value) / EN[kind]
            backup.parent.mkdir(parents=True, exist_ok=True)
            backup.write_bytes(value)
        for kind in ("main", "small"):
            world.pkg("en", kind).write_bytes(legacy[kind])
        world.diff("en").write_bytes(legacy["diff"])
        payload_dir = folder / "payload"
        payload_dir.mkdir()
        (payload_dir / (sha(legacy["diff"]) + ".pol")).write_bytes(legacy["diff"])

    return engine, seed_old_installer, originals, latest, legacy


def test_upgrade_reads_old_wwmpl_state_and_restores_originals(world, wwmpl, monkeypatch):
    engine, old_install, originals, latest, _ = wwmpl
    old_install()
    updater = engine()
    assert load_local_manifest(data_path(world.game, "en"), "en").version == "legacy"
    manifest = updater.install()
    assert manifest.version == "2.4-build-26886319"
    assert world.pkg("en").read_bytes() == latest["main"]
    assert world.diff("en").read_bytes() == OLD_DIFF
    assert manifest.files[EN["diff"]].original == sha(OLD_DIFF)
    assert manifest.files[EN["diff"]].alternate_original == sha(originals["diff"])

    updater.CONFIRM_SECONDS = 0.1
    monkeypatch.setattr(operations, "start_game", lambda *_: world.diff("en").write_bytes(originals["diff"]))
    updater.launch(str(world.game), "steam")
    assert world.diff("en").read_bytes() == latest["diff"]
    assert updater.restore() == []
    assert world.pkg("en").read_bytes() == originals["main"]
    assert world.pkg("en", "small").read_bytes() == originals["small"]
    assert world.diff("en").read_bytes() == OLD_DIFF
    assert load_local_manifest(data_path(world.game, "en"), "en") is None


def test_restores_old_fork_without_reinstall(world, wwmpl):
    engine, old_install, originals, _, _ = wwmpl
    old_install()
    assert engine().restore() == []
    assert world.pkg("en").read_bytes() == originals["main"]
    assert world.diff("en").read_bytes() == OLD_DIFF


def test_migration_restores_old_package_when_launcher_uses_localdata(world, wwmpl):
    engine, old_install, originals, latest, _ = wwmpl
    old_install()
    active_main = world.game / DIFF_DIR / EN["main"]
    active_main.write_bytes(originals["main"])
    installer = engine()
    installer.install()
    assert active_main.read_bytes() == latest["main"]
    assert world.pkg("en").read_bytes() == originals["main"]
    assert installer.restore() == []
    assert active_main.read_bytes() == originals["main"]


@pytest.mark.parametrize(("language", "variant"), [("en", "full"), ("de", "story"), ("de", "full")])
def test_archive_variants_use_published_wwmpl_files(world, wwmpl, language, variant):
    engine, _, _, _, legacy = wwmpl
    world.install_game_files(language)
    installer = engine(language, variant)
    assert installer.install().version == "legacy"
    assert world.pkg(language).read_bytes() == legacy["main"]
    if language == "de":
        assert world.pkg("de", "small").read_bytes() == legacy["small"]
    assert installer.restore() == []
    assert world.pkg(language).read_bytes() == world.original(language, "main")
    if language == "de":
        assert not world.pkg("de", "small").exists()


def test_corrupt_second_part_leaves_game_unchanged(world, wwmpl):
    engine, _, originals, _, _ = wwmpl
    part = world.repo / RAW_PATH / (EN["main"] + ".002")
    contents = part.read_bytes()
    part.write_bytes(bytes([contents[0] ^ 1]) + contents[1:])
    with pytest.raises(OperationError, match="suma kontrolna"):
        engine().install()
    assert world.pkg("en").read_bytes() == originals["main"]
    assert load_local_manifest(data_path(world.game, "en"), "en") is None


def test_previous_recovery_leaves_new_diff_downloaded_by_game(world, wwmpl):
    engine, old_install, _, _, legacy = wwmpl
    old_install()
    journal = Journal(world.game)
    diff = world.diff("en")
    journal.prepare([(diff, sha(legacy["diff"]), [None, sha(OLD_DIFF)])])
    hotfix = b"new LocalData diff downloaded by Steam"
    diff.write_bytes(hotfix)

    with pytest.raises(OperationError, match="Odzyskiwanie wymaga"):
        engine().install()

    assert diff.read_bytes() == hotfix
    assert journal.pending.exists()
    assert world.pkg("en").read_bytes() == legacy["main"]
