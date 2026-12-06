from __future__ import annotations

import json
from pathlib import Path

from tools.scan_yara import compile_rules, iter_files, scan_files

ROOT = Path(__file__).resolve().parents[1]


def test_rules_compile() -> None:
    rules = compile_rules(ROOT / "rules" / "yara")
    assert rules is not None


def test_benign_text_does_not_match(tmp_path: Path) -> None:
    benign = tmp_path / "notes.txt"
    benign.write_text("AsyncRAT is discussed in this detection note.\n", encoding="utf-8")

    rules = compile_rules(ROOT / "rules" / "yara")
    hits = scan_files([benign], rules, timeout=10)
    assert hits == []


def test_scan_directory_reports_hits(tmp_path: Path) -> None:
    good = tmp_path / "good.txt"
    good.write_text("hello", encoding="utf-8")

    rules = compile_rules(ROOT / "rules" / "yara")
    files = iter_files(tmp_path, max_bytes=1024 * 1024)
    assert good in files
    assert scan_files(files, rules, timeout=10) == []


def test_generic_script_strings_do_not_match() -> None:
    # Regression: ActiveXObject + fromCharCode + eval( alone matched 30 real
    # goodware files under C:\Program Files. The rule must require a
    # script-host plus remote-fetch chain.
    sample = ROOT / "tests" / "fixtures" / "goodware" / "generic-script.js"

    rules = compile_rules(ROOT / "rules" / "yara")
    assert scan_files([sample], rules, timeout=10) == []


def test_cli_writes_json(tmp_path: Path) -> None:
    target = tmp_path / "target.txt"
    target.write_text("benign", encoding="utf-8")
    output = tmp_path / "out" / "results.json"

    from tools.scan_yara import main

    status = main([str(target), "--json", str(output)])
    assert status == 0
    assert json.loads(output.read_text(encoding="utf-8")) == []
