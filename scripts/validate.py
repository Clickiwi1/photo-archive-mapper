"""Validate the standalone Agent Skill package structure; not runtime functionality."""
from pathlib import Path
import re
import yaml

root = Path(__file__).resolve().parents[1]
raw = (root / 'SKILL.md').read_text(encoding='utf-8')
assert raw.startswith('---\n'), 'Missing YAML frontmatter'
_, header, body = raw.split('---', 2)
data = yaml.safe_load(header)
name = data['name']
assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) and len(name) <= 64
assert name == 'photo-archive-mapper'
assert root.name == name or root.name.startswith(name + '-'), 'Unexpected checkout directory'
assert isinstance(data['description'], str) and 0 < len(data['description']) <= 1024
assert len(data.get('compatibility', '')) <= 500
assert len(body.splitlines()) < 500
for path in re.findall(r'\]\((references/[^)]+)\)', body):
    assert (root / path).is_file(), path
for path in ('README.md', 'CHANGELOG.md', 'references/design.md', 'references/search.md', 'references/safety.md', 'references/testing.md'):
    assert (root / path).is_file(), path
print('PASS: Agent Skill structure, YAML fields, reference links and required package files')
