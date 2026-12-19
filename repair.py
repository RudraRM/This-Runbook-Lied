"""Local incident diagnosis. Ticket text is data, never a command."""
from dataclasses import dataclass
from pathlib import Path
import os
import re
import hashlib


def read(path, limit):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Choose a regular file.")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"File exceeds {limit // 1048576} MiB.")
    return data


def parse(text):
    if not re.search(r"(?i)\b(ticket|incident|inc[- ]?\d+)\b", text):
        raise ValueError("Include an incident ticket or INC number.")
    paths = re.findall(r"(?im)^\s*(?:path|target|url|file|directory|route)\s*:\s*(\S+)[ \t]*$", text)
    if not paths:
        paths = re.findall(r"(?i)\bGET\s+(/\S*)", text)
    if len(set(paths)) != 1:
        raise ValueError("Specify one target on a line like Path: /help.html")
    path = paths[0].removeprefix("/")
    directory = bool(re.search(r"(?i)\b(?:missing (?:directory|folder)|(?:directory|folder) (?:missing|not found))\b", text))
    if not directory and not re.search(r"(?i)\b(404|ENOENT|missing file|file not found)\b", text):
        raise ValueError("No supported missing file or directory incident detected.")
    if not directory and (not path or path.endswith("/")):
        path += "index.html"
    parts = path.rstrip("/").split("/")
    for part in parts:
        if (not re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]{0,127}", part)
                or part.endswith(".") or re.fullmatch(r"(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?", part)):
            raise ValueError("Unsafe or ambiguous path. Use a simple relative path.")
    return Path(*parts), directory


@dataclass(frozen=True)
class Plan:
    root: Path
    relative: Path
    directory: bool
    backup: Path | None = None
    digest: str = ""

    @property
    def target(self):
        return self.root / self.relative

    def check(self):
        if self.root.resolve(strict=True) != self.root or not self.root.is_dir():
            raise ValueError("The selected root changed.")
        parent = self.root
        for part in self.relative.parts[:-1]:
            parent /= part
            if parent.is_symlink() or parent.is_junction() or not parent.is_dir():
                raise ValueError("A parent is missing or linked. Check the selected root.")
        if os.path.lexists(self.target):
            raise ValueError("Target already exists. No overwrite allowed. Check routing or permissions.")

    def apply(self):
        self.check()
        if self.directory:
            self.target.mkdir()
            if not self.target.is_dir():
                raise OSError("Directory verification failed.")
            return "Verified directory creation"
        data = read(self.backup, 32 << 20)
        if hashlib.sha256(data).hexdigest() != self.digest:
            raise ValueError("Backup changed. Review the incident again.")
        with self.target.open("xb") as out:
            out.write(data)
        if read(self.target, 32 << 20) != data:
            raise OSError("Restored bytes differ. Inspect the destination.")
        return f"Verified {len(data):,} bytes against the backup"


def diagnose(text, root, backup=None):
    path, directory = parse(text)
    plan = Plan(root.resolve(strict=True), path, directory)
    plan.check()
    if directory or backup is None:
        return plan
    if backup.name != path.name:
        raise ValueError("Choose a backup with the same filename as the missing file.")
    data = read(backup, 32 << 20)
    if not data:
        raise ValueError("Empty backup. Select a known-good copy.")
    return Plan(plan.root, path, False, backup, hashlib.sha256(data).hexdigest())
