from __future__ import annotations

import importlib.util
from argparse import Namespace
from pathlib import Path


def load_module():
    module_path = Path(__file__).resolve().parents[1] / "scripts" / "automate_incoming_parts.py"
    spec = importlib.util.spec_from_file_location("automate_incoming_parts", module_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load automate_incoming_parts module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_simple_fzp(path: Path, module_id: str, image_ref: str = "breadboard.svg") -> None:
    content = (
        '<module moduleId="'
        + module_id
        + '">\n'
        + '  <views><breadboardView><layers image="'
        + image_ref
        + '"/></breadboardView></views>\n'
        + "</module>\n"
    )
    path.write_text(content, encoding="utf-8")


def write_multiview_fzp_with_flat_images(path: Path, module_id: str) -> None:
    content = (
        '<module moduleId="'
        + module_id
        + '">\n'
        + "  <views>\n"
        + '    <breadboardView><layers image="breadboard.svg"/></breadboardView>\n'
        + '    <schematicView><layers image="schematic.svg"/></schematicView>\n'
        + '    <pcbView><layers image="pcb.svg"/></pcbView>\n'
        + "  </views>\n"
        + "</module>\n"
    )
    path.write_text(content, encoding="utf-8")


def seed_flat_channel_assets(component_dir: Path) -> None:
    (component_dir / "breadboard.svg").write_text("<svg/>", encoding="utf-8")
    (component_dir / "schematic.svg").write_text("<svg/>", encoding="utf-8")
    (component_dir / "pcb.svg").write_text("<svg/>", encoding="utf-8")


def test_find_component_dirs_returns_sorted_directories_only(tmp_path):
    module = load_module()

    incoming_dir = tmp_path / "incoming"
    incoming_dir.mkdir(parents=True)
    (incoming_dir / "zeta").mkdir()
    (incoming_dir / "alpha").mkdir()
    (incoming_dir / "notes.txt").write_text("x", encoding="utf-8")

    found = module.find_component_dirs(incoming_dir)

    assert [path.name for path in found] == ["alpha", "zeta"]


def test_find_single_fzp_handles_zero_one_and_many(tmp_path):
    module = load_module()

    empty_dir = tmp_path / "empty"
    empty_dir.mkdir(parents=True)
    assert module.find_single_fzp(empty_dir) is None

    one_dir = tmp_path / "one"
    one_dir.mkdir(parents=True)
    one_fzp = one_dir / "part.fzp"
    write_simple_fzp(one_fzp, "one-id")
    assert module.find_single_fzp(one_dir) == one_fzp

    many_dir = tmp_path / "many"
    many_dir.mkdir(parents=True)
    write_simple_fzp(many_dir / "a.fzp", "a-id")
    write_simple_fzp(many_dir / "b.fzp", "b-id")
    assert module.find_single_fzp(many_dir) is None


def test_normalize_fzp_image_paths_updates_manifest_and_creates_backup(tmp_path):
    module = load_module()

    component_dir = tmp_path / "CompA"
    component_dir.mkdir(parents=True)
    fzp_path = component_dir / "part.fzp"
    write_simple_fzp(fzp_path, "example-id", "breadboard.svg")
    (component_dir / "breadboard.svg").write_text("<svg/>", encoding="utf-8")

    changed = module.normalize_fzp_image_paths(component_dir, fzp_path, dry_run=False)

    assert changed is True
    assert 'image="breadboard/breadboard.svg"' in fzp_path.read_text(encoding="utf-8")
    assert (component_dir / "part.fzp.layout.bak").exists()
    assert not (component_dir / "breadboard.svg").exists()
    assert (component_dir / "breadboard" / "breadboard.svg").exists()


def test_normalize_fzp_image_paths_updates_all_channels_and_paths(tmp_path):
    module = load_module()

    component_dir = tmp_path / "CompChannels"
    component_dir.mkdir(parents=True)
    fzp_path = component_dir / "part.fzp"
    write_multiview_fzp_with_flat_images(fzp_path, "mod-channels")
    seed_flat_channel_assets(component_dir)

    changed = module.normalize_fzp_image_paths(component_dir, fzp_path, dry_run=False)
    updated = fzp_path.read_text(encoding="utf-8")

    assert changed is True
    assert 'image="breadboard/breadboard.svg"' in updated
    assert 'image="schematic/schematic.svg"' in updated
    assert 'image="pcb/pcb.svg"' in updated
    assert (component_dir / "breadboard" / "breadboard.svg").exists()
    assert (component_dir / "schematic" / "schematic.svg").exists()
    assert (component_dir / "pcb" / "pcb.svg").exists()


def test_normalize_fzp_image_paths_dry_run_preserves_filesystem_but_reports_change(tmp_path):
    module = load_module()

    component_dir = tmp_path / "CompDryRun"
    component_dir.mkdir(parents=True)
    fzp_path = component_dir / "part.fzp"
    write_multiview_fzp_with_flat_images(fzp_path, "mod-dry")
    original = fzp_path.read_text(encoding="utf-8")
    seed_flat_channel_assets(component_dir)

    changed = module.normalize_fzp_image_paths(component_dir, fzp_path, dry_run=True)

    assert changed is True
    assert fzp_path.read_text(encoding="utf-8") == original
    assert (component_dir / "breadboard.svg").exists()
    assert (component_dir / "schematic.svg").exists()
    assert (component_dir / "pcb.svg").exists()
    assert not (component_dir / "part.fzp.layout.bak").exists()


def test_fix_duplicate_module_ids_changes_only_duplicates(tmp_path):
    module = load_module()

    component_dir = tmp_path / "CompB"
    component_dir.mkdir(parents=True)

    first = component_dir / "part.first.fzp"
    second = component_dir / "part.second.fzp"
    write_simple_fzp(first, "duplicate-id")
    write_simple_fzp(second, "duplicate-id")

    changes = module.fix_duplicate_module_ids([first, second], dry_run=False)

    assert len(changes) == 1
    _, old_mid, new_mid, renamed_path = changes[0]
    expected_hash = module.short_hash("duplicate-id")
    assert old_mid == "duplicate-id"
    assert new_mid == f"m5stack_ir_{expected_hash}_v1"
    assert renamed_path.name == f"part.{new_mid}.fzp"
    assert renamed_path.exists()
    assert (component_dir / "part.second.fzp.module_id.bak").exists()
    assert new_mid in renamed_path.read_text(encoding="utf-8")


def test_fix_duplicate_module_ids_returns_empty_for_unique_module_ids(tmp_path):
    module = load_module()

    component_dir = tmp_path / "CompUnique"
    component_dir.mkdir(parents=True)
    first = component_dir / "part.first.fzp"
    second = component_dir / "part.second.fzp"
    write_simple_fzp(first, "id-one")
    write_simple_fzp(second, "id-two")

    changes = module.fix_duplicate_module_ids([first, second], dry_run=False)

    assert changes == []


def test_print_duplicate_module_id_changes_respects_rename_branch(capsys):
    module = load_module()

    old_a = Path("part.a.fzp")
    old_b = Path("part.b.fzp")
    renamed = Path("part.new.fzp")

    module.print_duplicate_module_id_changes(
        [
            (old_a, "old-a", "new-a", old_a),
            (old_b, "old-b", "new-b", renamed),
        ]
    )
    output = capsys.readouterr().out

    assert "MODULE ID FIX: part.a.fzp :: old-a -> new-a" in output
    assert "MODULE ID FIX: part.b.fzp :: old-b -> new-b" in output
    assert "RENAMED: part.b.fzp -> part.new.fzp" in output
    assert "RENAMED: part.a.fzp ->" not in output


def test_main_returns_zero_when_no_component_folders_found(tmp_path, monkeypatch, capsys):
    module = load_module()

    args = Namespace(
        incoming_dir=str(tmp_path / "missing-components"),
        output_dir=str(tmp_path / "dist"),
        bundle=False,
        dry_run=False,
        fix_duplicate_module_ids=False,
    )
    monkeypatch.setattr(module, "parse_args", lambda: args)

    result = module.main()
    output = capsys.readouterr().out

    assert result == 0
    assert "No component folders found." in output


def test_main_dry_run_skips_verification_pipeline(tmp_path, monkeypatch, capsys):
    module = load_module()

    incoming_dir = tmp_path / "incoming" / "components"
    component_dir = incoming_dir / "CompC"
    component_dir.mkdir(parents=True)
    write_simple_fzp(component_dir / "part.fzp", "mod-c", "breadboard/breadboard.svg")

    output_dir = tmp_path / "dist"
    args = Namespace(
        incoming_dir=str(incoming_dir),
        output_dir=str(output_dir),
        bundle=False,
        dry_run=True,
        fix_duplicate_module_ids=False,
    )

    monkeypatch.setattr(module, "parse_args", lambda: args)

    called = {"value": False}

    def _should_not_run(*_args, **_kwargs):
        called["value"] = True
        return 0

    monkeypatch.setattr(module, "run_verify_and_bundle", _should_not_run)

    result = module.main()
    output = capsys.readouterr().out

    assert result == 0
    assert called["value"] is False
    assert "Dry-run mode: verification/bundling step skipped." in output
    assert "Running verification pipeline..." not in output


def test_main_non_dry_run_calls_verification_pipeline(tmp_path, monkeypatch, capsys):
    module = load_module()

    incoming_dir = tmp_path / "incoming" / "components"
    component_dir = incoming_dir / "CompD"
    component_dir.mkdir(parents=True)
    write_simple_fzp(component_dir / "part.fzp", "mod-d", "breadboard/breadboard.svg")

    output_dir = tmp_path / "dist"
    args = Namespace(
        incoming_dir=str(incoming_dir),
        output_dir=str(output_dir),
        bundle=True,
        dry_run=False,
        fix_duplicate_module_ids=False,
    )

    monkeypatch.setattr(module, "parse_args", lambda: args)

    called = {"value": False}

    def _run(in_dir: Path, out_dir: Path, bundle: bool):
        called["value"] = True
        assert in_dir == incoming_dir.resolve()
        assert out_dir == output_dir.resolve()
        assert bundle is True
        return 7

    monkeypatch.setattr(module, "run_verify_and_bundle", _run)

    result = module.main()
    output = capsys.readouterr().out

    assert result == 7
    assert called["value"] is True
    assert "Running verification pipeline..." in output
