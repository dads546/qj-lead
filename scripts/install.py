#!/usr/bin/env python3
"""Install the portable .opencode bundle; preview by default, never overwrite."""

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
BUNDLE_FILES = (
    'agents/qj-lead.md', 'agents/qj-analyst.md', 'agents/qj-coder-a.md',
    'agents/qj-coder-b.md', 'agents/qj-qa.md',
    'skills/minimal-schema-design/SKILL.md',
    'qj-lead/WORKFLOW.md', 'qj-lead/PROJECT.example.md', 'qj-lead/templates/REQ.md',
)


class InstallError(Exception):
    pass


def plan_install(source: Path, target: Path):
    if not target.is_dir():
        raise InstallError(f'Target must be an existing project directory: {target}')
    if target.is_symlink():
        raise InstallError(f'Target must not be a symlink: {target}')
    target = target.resolve()
    if not source.is_dir():
        raise InstallError(f'Missing bundle: {source}')
    create, same, conflicts = [], [], []
    for item in BUNDLE_FILES:
        src = source / item
        for part in [src, *src.parents]:
            if part.is_symlink():
                raise InstallError(f'Source bundle must not contain symlinks: {part}')
            if part == source:
                break
        if not src.is_file():
            raise InstallError(f'Missing bundle file: {src}')
        relative = Path('.opencode') / src.relative_to(source)
        dst = target / relative
        blocked = None
        for part in [dst, *dst.parents]:
            if part == target:
                break
            if part.is_symlink() or (part != dst and part.exists() and not part.is_dir()):
                blocked = part
                break
        if blocked:
            conflicts.append(f'{relative}: unsafe destination component {blocked.name}')
        elif dst.exists():
            if dst.is_file() and dst.read_bytes() == src.read_bytes():
                same.append(relative)
            else:
                conflicts.append(f'{relative}: existing content differs')
        else:
            create.append((src, dst, relative))
    if not create and not same and not conflicts:
        raise InstallError('Bundle contains no files')
    if conflicts:
        raise InstallError('No files installed; resolve conflicts first:\n' + '\n'.join(conflicts))
    return create, same


def install(source: Path, target: Path, apply=False):
    create, same = plan_install(source, target)
    for relative in same:
        print(f'UNCHANGED {relative}')
    for src, dst, relative in create:
        if apply:
            dst.parent.mkdir(parents=True, exist_ok=True)
            # Exclusive creation also protects a file created after preflight.
            with dst.open('xb') as stream:
                stream.write(src.read_bytes())
        print(f'{"INSTALLED" if apply else "WOULD INSTALL"} {relative}')
    print(f'{len(create)} new, {len(same)} unchanged. ' +
          ('Installed.' if apply else 'Preview only; use --apply to install.'))
    return len(create), len(same)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=Path, required=True,
                        help='Existing project root; relative to the current directory')
    parser.add_argument('--apply', action='store_true', help='Write the previewed files')
    args = parser.parse_args()
    try:
        install(ROOT / '.opencode', args.target.expanduser(), args.apply)
    except (InstallError, OSError) as error:
        print(f'ERROR: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
