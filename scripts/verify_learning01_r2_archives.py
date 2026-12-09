#!/usr/bin/env python3
"""Read-only SHA-256 validation of the three *published supplementary archives*.
Does not assert reproduction of Learning01-R2 development (120) or external (24) runs.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

EXPECTED = {"RULES_R2_EVIDENCE.tar.gz", "LEARNING01_R2_DECISION_AUDIT.tar.gz", "pilot-orchestrator-002.tar.gz"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    manifest = root / 'checksums' / 'ARCHIVES_SHA256SUMS.txt'
    errors = []
    if not manifest.is_file():
        raise SystemExit(f'Missing manifest: {manifest}')
    rows={}
    for lineno, raw in enumerate(manifest.read_text(encoding='utf-8').splitlines(),1):
        if not raw.strip() or raw.lstrip().startswith('#'): continue
        match=re.fullmatch(r'([0-9a-fA-F]{64})\s+\*?([^/\\]+)',raw.strip())
        if not match:
            errors.append(f'Invalid manifest line {lineno}'); continue
        digest,name=match.groups()
        if name in rows: errors.append(f'Duplicate entry: {name}')
        rows[name]=digest.lower()
    if set(rows)!=EXPECTED:
        errors.append(f'Wrong entries: missing={sorted(EXPECTED-set(rows))}, unexpected={sorted(set(rows)-EXPECTED)}')
    checked=[]
    for name in sorted(EXPECTED):
        target=root/'archives'/name
        if not target.is_file(): target=root/name
        if not target.is_file():
            errors.append(f'Missing archive: {name}');continue
        sha=hashlib.sha256()
        with target.open('rb') as f:
            for block in iter(lambda:f.read(1024*1024),b''):sha.update(block)
        actual=sha.hexdigest()
        if rows.get(name)!=actual:errors.append(f'SHA-256 mismatch: {name}')
        checked.append({'name':name,'sha256':actual,'match':rows.get(name)==actual})
    print(json.dumps({'scope':'three partial supplementary archives only','manifest':str(manifest),'checked':checked,'errors':errors,'ok':not errors},indent=2))
    raise SystemExit(1 if errors else 0)
if __name__=='__main__': main()
