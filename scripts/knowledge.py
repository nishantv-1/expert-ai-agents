"""Small verified-record selector for the existing file KB; records are data."""
import datetime
import hashlib
import json
import re
from pathlib import Path


def select(root, query, *, component, node_major, today=None):
    today = today or datetime.date.today()
    records = json.loads((root / 'docs/learning-records.json').read_text())
    words = set(re.findall(r'[a-z0-9-]+', query.lower()))
    grouped = {}
    for record in records:
        grouped.setdefault(record.get('id'), []).append(record)
    selected = []
    for identifier, copies in grouped.items():
        record = copies[0]
        # Conflicting duplicate IDs fail closed; identical records are deduplicated.
        if not identifier or any(other != record for other in copies[1:]):
            continue
        try:
            if (record['status'] != 'VERIFIED' or record['component'] != component
                    or record['node_major'] != node_major
                    or datetime.date.fromisoformat(record['expires_on']) < today):
                continue
            matches = sorted(words & set(record['keywords']))
            if len(matches) < 2 or not record['evidence']:
                continue
            for evidence in record['evidence']:
                path = root / evidence['path']
                if (not path.resolve().is_relative_to(root.resolve()) or path.is_symlink()
                        or hashlib.sha256(path.read_bytes()).hexdigest() != evidence['sha256']):
                    raise ValueError('Invalid knowledge evidence')
            # Only the reusable prose and provenance cross the task boundary, never source patches.
            selected.append({'id': identifier, 'path': 'docs/learning-records.json#' + identifier,
                'matched_keywords': matches, 'rationale': f'{len(matches)} task keywords; verified backend/Node {node_major} evidence',
                'record_sha256': hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest(),
                'principle': record['principle'], 'constraints': record['constraints'],
                'prevention': record['prevention'], 'evidence': record['evidence']})
        except (KeyError, OSError, TypeError, ValueError):
            continue
    return sorted(selected, key=lambda r: (-len(r['matched_keywords']), r['id']))[:1]
