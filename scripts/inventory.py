#!/usr/bin/env python3
"""List candidate project files without reading contents or executing code."""
import argparse
import json
import os
import re
from pathlib import Path

SKIP_DIRS = {
    "node_modules", "vendor", "dist", "build", "target", "coverage",
    "__pycache__", "venv", "env", "data", "logs", "secrets", "private",
    "deriveddata", "pods", "out", "bin", "obj"
}
EXTENSIONS = {".md", ".rst", ".txt", ".py", ".js", ".mjs", ".cjs", ".ts",
              ".tsx", ".jsx", ".swift", ".go", ".rs", ".java", ".kt",
              ".command", ".sh", ".zsh", ".bash", ".ps1", ".bat",
              ".cs", ".rb", ".php", ".html", ".css", ".sql", ".toml",
              ".yaml", ".yml"}
MANIFESTS = {"package.json", "pyproject.toml", "cargo.toml", "go.mod",
             "package.swift", "pom.xml", "gemfile", "composer.json",
             "readme", "makefile", "dockerfile", "justfile"}
SENSITIVE = re.compile(r"(^|[._-])(secret|secrets|credential|credentials|password|passwd|token|tokens|private|apikey|api-key|keystore)([._-]|$)", re.I)

def inventory(root: Path, max_depth: int = 5, max_files: int = 300) -> dict:
    if not root.is_dir():
        raise ValueError("The selected root must be an existing directory.")
    if not 1 <= max_depth <= 8 or not 1 <= max_files <= 2000:
        raise ValueError("Depth must be 1..8 and max-files must be 1..2000.")
    files = []
    skipped = 0
    visited = 0
    truncated = False

    def visit(folder: Path, depth: int) -> None:
        nonlocal skipped, visited, truncated
        try:
            entries = sorted(os.scandir(folder), key=lambda e: e.name.casefold())
        except OSError:
            skipped += 1
            return
        for entry in entries:
            if truncated:
                return
            visited += 1
            if visited > 20000:
                truncated = True
                return
            name = entry.name
            low = name.casefold()
            try:
                if name.startswith(".") or SENSITIVE.search(name) or entry.is_symlink():
                    skipped += 1
                    continue
                if entry.is_dir(follow_symlinks=False):
                    if low in SKIP_DIRS or depth >= max_depth:
                        skipped += 1
                    else:
                        visit(Path(entry.path), depth + 1)
                elif entry.is_file(follow_symlinks=False):
                    path = Path(entry.path)
                    if low not in MANIFESTS and path.suffix.casefold() not in EXTENSIONS:
                        continue
                    if len(files) >= max_files:
                        truncated = True
                        continue
                    files.append(path.relative_to(root).as_posix())
            except OSError:
                skipped += 1

    visit(root, 1)
    return {"files": files, "truncated": truncated, "skipped_entries": skipped,
            "note": "Names only; no file contents or project commands were executed."}

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--max-depth", type=int, default=5)
    parser.add_argument("--max-files", type=int, default=300)
    args = parser.parse_args()
    try:
        result = inventory(args.root.resolve(), args.max_depth, args.max_files)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
