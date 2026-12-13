#!/usr/bin/env python3
"""Validate the portable bundle and local documentation links, without model calls."""

import json
from pathlib import Path
import re
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
AGENTS = {'qj-lead': 'primary', 'qj-analyst': 'subagent',
          'qj-coder-a': 'subagent', 'qj-coder-b': 'subagent', 'qj-qa': 'subagent'}


def validate(root=ROOT):
    errors = []
    files = [p for p in root.rglob('*') if p.is_file()
             and not any(part in {'.git', '__pycache__', '.qj-lead'}
                         for part in p.relative_to(root).parts)]
    for path in files:
        if path.is_symlink():
            errors.append(f'Nonportable symlink: {path.relative_to(root)}')
            continue
        if path.suffix not in {'.md', '.py', '.json', '.yml', '.yaml'}:
            continue
        text = path.read_text(encoding='utf-8')
        if re.search(r'/(?:Users|home)/[a-zA-Z0-9_.-]+/|[A-Z]:\\Users\\[a-zA-Z0-9_.-]+\\', text):
            errors.append(f'Machine-specific path: {path.relative_to(root)}')
        if path.suffix == '.md':
            # Ignore code examples; resolve actual Markdown links only.
            prose = re.sub(r'^```[^\n]*\n.*?^```\s*$', '', text,
                           flags=re.MULTILINE | re.DOTALL)
            for match in re.finditer(r'\[[^\]]+\]\(([^)]+)\)', prose):
                url = match[1].split('#')[0]
                if not url or re.match(r'[a-zA-Z][a-zA-Z0-9+.-]*:', url):
                    continue
                if not (path.parent / unquote(url)).exists():
                    errors.append(f'Broken link: {path.relative_to(root)} -> {url}')
    for agent, mode in AGENTS.items():
        path = root / '.opencode/agents' / f'{agent}.md'
        if not path.is_file():
            errors.append(f'Missing agent: {agent}')
            continue
        text = path.read_text()
        if not text.startswith('---\n') or '\n---\n' not in text[4:]:
            errors.append(f'Missing frontmatter: {agent}')
            continue
        frontmatter = text.split('---', 2)[1]
        if not re.search(rf'^mode: {mode}$', frontmatter, re.MULTILINE):
            errors.append(f'Wrong mode: {agent}')
        if not re.search(r'^description: .+', frontmatter, re.MULTILINE):
            errors.append(f'Missing description: {agent}')
        if re.search(r'^model:', frontmatter, re.MULTILINE):
            errors.append(f'Public default must inherit the model: {agent}')
    skill = root / '.opencode/skills/minimal-schema-design/SKILL.md'
    if not skill.is_file():
        errors.append('Missing schema skill')
    else:
        frontmatter = skill.read_text().split('---', 2)[1]
        if 'name: minimal-schema-design' not in frontmatter or 'description:' not in frontmatter:
            errors.append('Invalid schema skill metadata')
    try:
        config = json.loads((root / 'opencode.json').read_text())
        if config.get('default_agent') != 'qj-lead':
            errors.append('Unexpected default agent')
    except (OSError, ValueError) as error:
        errors.append(f'Invalid root config: {error}')
    return errors


if __name__ == '__main__':
    issues = validate()
    for issue in issues:
        print('FAIL', issue)
    if not issues:
        print('PASS: bundle structure, portable paths, agent metadata and local links')
        print('Static validation only; no model behavior or business workflow was evaluated.')
    raise SystemExit(bool(issues))
