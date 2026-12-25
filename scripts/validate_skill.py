#!/usr/bin/env python3
"""Validate Sift Agent Skill structure, frontmatter, safety, and CLI examples."""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "sift"
SKILL_MD = SKILL_DIR / "SKILL.md"
OPENAI_YAML = SKILL_DIR / "agents" / "openai.yaml"

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
CODE_BLOCK_RE = re.compile(r"```(?:bash|sh|zsh)\n(.*?)```", re.DOTALL)
SECRET_PATTERNS = [
    re.compile(r"/Users/[A-Za-z0-9._-]+"),
    re.compile(r"C:\\Users\\[A-Za-z0-9._-]+"),
    re.compile(r"Bearer\s+[A-Za-z0-9_\-]{16,}"),
    re.compile(r"SESSDATA\s*=", re.IGNORECASE),
    re.compile(r"BDUSS\s*=", re.IGNORECASE),
]


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter '---'")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("SKILL.md missing closing frontmatter '---'")
    raw_fm = text[4:end]
    body = text[end + 5 :]

    fields: dict[str, str] = {}
    lines = raw_fm.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.strip().startswith("#"):
            i += 1
            continue
        if ":" not in line:
            raise ValueError(f"Invalid frontmatter line: {line!r}")
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val in (">-", ">", "|-", "|"):
            block: list[str] = []
            i += 1
            while i < len(lines) and (lines[i].startswith("  ") or lines[i].strip() == ""):
                block.append(lines[i].strip())
                i += 1
            fields[key] = " ".join(p for p in block if p)
            continue
        fields[key] = val.strip('"').strip("'")
        i += 1
    return fields, body


def validate_skill_md() -> list[str]:
    errors: list[str] = []
    if not SKILL_MD.is_file():
        return [f"Missing {SKILL_MD}"]

    text = SKILL_MD.read_text(encoding="utf-8")
    try:
        fm, body = parse_frontmatter(text)
    except ValueError as exc:
        return [str(exc)]

    name = fm.get("name", "")
    desc = fm.get("description", "")
    if name != SKILL_DIR.name:
        errors.append(f"frontmatter name {name!r} must match directory name {SKILL_DIR.name!r}")
    if not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"invalid skill name {name!r}")
    if not desc:
        errors.append("frontmatter description must not be empty")
    if len(desc) > 1024:
        errors.append(f"frontmatter description too long ({len(desc)} > 1024)")

    allowed_keys = {"name", "description", "license", "compatibility", "metadata"}
    extra_keys = set(fm.keys()) - allowed_keys
    if extra_keys:
        errors.append(f"unexpected frontmatter keys: {sorted(extra_keys)}")

    # Check relative links resolve inside skill dir
    for target in LINK_RE.findall(body):
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        clean = target.split("#", 1)[0]
        resolved = (SKILL_DIR / clean).resolve()
        if not resolved.exists():
            errors.append(f"broken relative link in SKILL.md: {target}")

    # Ensure key safety & operational sections exist
    required_terms = [
        "doctor",
        "inspect",
        "download",
        "tasks",
        "search",
        "cloud",
        "SUBMISSION_UNKNOWN",
        "--json",
        "file.exists",
    ]
    for term in required_terms:
        if term not in body:
            errors.append(f"SKILL.md missing required operational reference: {term!r}")

    return errors


def validate_openai_yaml() -> list[str]:
    errors: list[str] = []
    if not OPENAI_YAML.is_file():
        return [f"Missing {OPENAI_YAML}"]
    text = OPENAI_YAML.read_text(encoding="utf-8")
    for required in ("interface:", "display_name:", "short_description:", "default_prompt:", "sift-cli"):
        if required not in text:
            errors.append(f"agents/openai.yaml missing required field/token: {required!r}")
    return errors


def validate_no_secrets() -> list[str]:
    errors: list[str] = []
    for path in ROOT.rglob("*"):
        if path.is_dir() or ".git" in path.parts or path.name == ".DS_Store":
            continue
        if path == Path(__file__).resolve():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pat in SECRET_PATTERNS:
            m = pat.search(text)
            if m:
                errors.append(f"potential secret/local path {m.group(0)!r} found in {path.relative_to(ROOT)}")
    return errors


def substitute_placeholders(args: list[str]) -> list[str]:
    mapping = {
        "<URL>": "https://example.com/watch?v=demo123",
        "<URL1> <URL2>": "https://example.com/watch?v=demo1 https://example.com/file.mp4",
        "<TASK_ID>": "vid-42",
        "<HISTORY_ID>": "42",
        "<JOB_ID>": "11",
        "<QUERY>": "Shutter priority",
        "<TEXT>": "Shutter priority",
        "<DIR>": "./clips",
        "<PATH>": ".",
    }
    out: list[str] = []
    for a in args:
        out.append(mapping.get(a, a))
    return out


def validate_cli_examples(cli_bin: str | None) -> tuple[list[str], int]:
    errors: list[str] = []
    text = SKILL_MD.read_text(encoding="utf-8")
    cmds: list[list[str]] = []
    for block in CODE_BLOCK_RE.findall(text):
        for raw_line in block.splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            tokens = shlex.split(line)
            if tokens and tokens[0] == "sift-cli":
                cmds.append(tokens[1:])

    if not cmds:
        return ["No `sift-cli` example commands found in SKILL.md"], 0

    for argv in cmds:
        if "--json" not in argv:
            errors.append(f"Example command missing --json: sift-cli {' '.join(argv)}")
        if "--token" in argv:
            errors.append(f"Example command must never pass --token: sift-cli {' '.join(argv)}")

    if not cli_bin:
        return errors, len(cmds)

    # Run each example against sift-cli with NO token (and isolated env) so it validates
    # argument parsing cleanly: valid syntax must fail with TOKEN_MISSING (exit 3),
    # NEVER INVALID_ARGUMENT / INVALID_RANGE / INVALID_QUALITY (exit 2).
    clean_env = {
        "PATH": os.environ.get("PATH", ""),
        "HOME": "/nonexistent-sift-validate-home",
        "XDG_CONFIG_HOME": "/nonexistent-sift-validate-xdg",
    }
    for argv in cmds:
        real_args = substitute_placeholders(argv)
        proc = subprocess.run(
            [cli_bin, *real_args],
            env=clean_env,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 2:
            errors.append(
                f"CLI rejected example arguments (exit 2): sift-cli {' '.join(real_args)} -> {proc.stdout.strip()} {proc.stderr.strip()}"
            )
            continue
        try:
            payload = json.loads(proc.stdout)
        except json.JSONDecodeError as exc:
            errors.append(
                f"CLI example did not emit valid JSON: sift-cli {' '.join(real_args)} -> {exc} (stdout={proc.stdout!r})"
            )
            continue
        if payload.get("schemaVersion") != 1:
            errors.append(f"Unexpected schemaVersion for example {real_args}: {payload}")
        err_code = (payload.get("error") or {}).get("code")
        if err_code != "TOKEN_MISSING":
            errors.append(
                f"Expected TOKEN_MISSING after syntax validation for {real_args}, got code={err_code!r} (rc={proc.returncode})"
            )

    return errors, len(cmds)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate the Sift Agent Skill package.")
    parser.add_argument("--cli", help="Path to compiled sift-cli binary to validate SKILL.md example commands.")
    args = parser.parse_args()

    all_errors: list[str] = []
    all_errors.extend(validate_skill_md())
    all_errors.extend(validate_openai_yaml())
    all_errors.extend(validate_no_secrets())
    cli_errors, cmd_count = validate_cli_examples(args.cli)
    all_errors.extend(cli_errors)

    if all_errors:
        for e in all_errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1

    checked_note = f", verified {cmd_count} CLI examples against {args.cli}" if args.cli else f", syntax-checked {cmd_count} CLI examples"
    print(f"OK: skills/sift passed Agent Skills validation{checked_note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
