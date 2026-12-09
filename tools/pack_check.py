#!/usr/bin/env python3
"""Harbor submission package validator for W05 skill/ directory."""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path


ALLOWED_EXTS = {
    ".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".csv",
    ".tex", ".py", ".sh", ".js", ".html", ".css", ".svg",
}
ALLOWED_NO_EXT = {"LICENSE"}
MAX_FILES = 50
MAX_FILE_BYTES = 500 * 1024
MAX_TOTAL_BYTES = 2 * 1024 * 1024
SKILL_MAX_LINES = 180

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]

FORBIDDEN_IMPORTS = {"cv2", "numpy", "pandas", "scipy", "torch", "requests", "httpx", "PIL", "yaml"}


def _check_frontmatter(skill_md: Path, errors: list[str]) -> None:
    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()
    if len(lines) > SKILL_MAX_LINES:
        errors.append(f"SKILL.md has {len(lines)} lines (limit {SKILL_MAX_LINES}).")
    if not lines or lines[0].strip() != "---":
        errors.append("SKILL.md missing opening YAML frontmatter '---'.")
        return
    end_idx = None
    for i in range(1, min(len(lines), 30)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        errors.append("SKILL.md missing closing YAML frontmatter '---'.")
        return
    fm = "\n".join(lines[1:end_idx])
    if not re.search(r"(?m)^name\s*:\s*\S+", fm):
        errors.append("SKILL.md YAML frontmatter missing 'name'.")
    if not re.search(r"(?m)^description\s*:\s*\S+", fm):
        errors.append("SKILL.md YAML frontmatter missing 'description'.")


def _check_python_stdlib(py_file: Path, errors: list[str]) -> None:
    src = py_file.read_text(encoding="utf-8")
    try:
        tree = ast.parse(src, filename=str(py_file))
    except SyntaxError as exc:
        errors.append(f"Syntax error in {py_file.name}: {exc}")
        return
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if top in FORBIDDEN_IMPORTS:
                    errors.append(f"Forbidden non-stdlib import '{top}' in {py_file.name}")
        elif isinstance(node, ast.ImportFrom) and node.module:
            top = node.module.split(".")[0]
            if top in FORBIDDEN_IMPORTS:
                errors.append(f"Forbidden non-stdlib import '{top}' in {py_file.name}")


def check_pack(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    if not skill_dir.exists() or not skill_dir.is_dir():
        return [f"Skill directory not found: {skill_dir}"]

    all_entries = list(skill_dir.rglob("*"))
    files: list[Path] = []
    for entry in all_entries:
        if entry.is_symlink():
            errors.append(f"Symlink forbidden: {entry}")
            continue
        if "__pycache__" in entry.parts:
            errors.append(f"__pycache__ directory forbidden: {entry}")
            continue
        if entry.is_file():
            files.append(entry)

    if len(files) > MAX_FILES:
        errors.append(f"File count {len(files)} exceeds limit {MAX_FILES}.")

    total_bytes = 0
    for f in files:
        if f.suffix.lower() in {".pyc", ".pyo"}:
            errors.append(f"Bytecode file forbidden: {f}")
            continue
        if f.suffix:
            if f.suffix.lower() not in ALLOWED_EXTS:
                errors.append(f"Forbidden file extension '{f.suffix}': {f}")
        else:
            if f.name not in ALLOWED_NO_EXT:
                errors.append(f"Extensionless file forbidden: {f}")

        raw = f.read_bytes()
        size = len(raw)
        total_bytes += size
        if size > MAX_FILE_BYTES:
            errors.append(f"File exceeds 500 KB ({size} bytes): {f}")
        if b"\x00" in raw:
            errors.append(f"Binary NUL byte detected in {f}")
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            errors.append(f"Invalid UTF-8 in {f}")
            continue

        for pat in SECRET_PATTERNS:
            if pat.search(text):
                errors.append(f"Potential secret/credential pattern found in {f}")

        if f.suffix.lower() == ".py":
            _check_python_stdlib(f, errors)

    if total_bytes > MAX_TOTAL_BYTES:
        errors.append(f"Total package size {total_bytes} bytes exceeds 2 MB.")

    # Required root files
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        errors.append("Missing required root file: SKILL.md")
    else:
        _check_frontmatter(skill_md, errors)

    sub_md = skill_dir / "SUBMISSION.md"
    if not sub_md.exists():
        errors.append("Missing required root file: SUBMISSION.md")
    else:
        sub_text = sub_md.read_text(encoding="utf-8")
        for heading in ("好任务", "好作品", "好效果"):
            if heading not in sub_text:
                errors.append(f"SUBMISSION.md missing required section: '{heading}'")

    gh_txt = skill_dir / "GITHUB_URL.txt"
    if not gh_txt.exists():
        errors.append("Missing required root file: GITHUB_URL.txt")
    else:
        first_line = gh_txt.read_text(encoding="utf-8").splitlines()[0].strip() if gh_txt.read_text(encoding="utf-8").splitlines() else ""
        if not first_line.startswith("https://github.com/"):
            errors.append(f"GITHUB_URL.txt first line must be a valid GitHub HTTPS URL, got: '{first_line}'")

    return errors


def main(argv: list[str] | None = None) -> int:
    default_skill_dir = Path(__file__).resolve().parent.parent / "skill"
    skill_dir = Path(argv[0]) if argv else default_skill_dir
    errors = check_pack(skill_dir)
    if errors:
        print(f"PACK CHECK FAILED ({len(errors)} issues):")
        for e in errors:
            print(f"  - {e}")
        return 1
    files = [p for p in skill_dir.rglob("*") if p.is_file()]
    total_kb = sum(p.stat().st_size for p in files) / 1024.0
    print(f"PACK CHECK PASSED: {len(files)} UTF-8 text files, {total_kb:.1f} KB total, zero violations.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
