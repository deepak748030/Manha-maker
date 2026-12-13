#!/usr/bin/env python3
"""Sanity-check the repo structure and YouTube metadata before handing it off."""
from __future__ import annotations
import csv,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
REQUIRED=[
 'README.md','AGENTS.md','docs/MASTER_HANDOFF_PROMPT.md','docs/END_TO_END_WORKFLOW.md',
 'characters/CHARACTER_BIBLE.md','corrections/FEEDBACK_REGISTER.md',
 'project/part-51-55/metadata/YouTube_Title_Description_Tags_51-55.txt',
 'project/part-51-55/qa/final_master_QA.json','manifests/drive_manifest.json',
 'manifests/source_media_manifest.csv','assets/thumbnails/final/YouTube_Thumbnail_51-55.jpg'
]
errors=[]
for rel in REQUIRED:
 if not (R/rel).is_file():errors.append(f'missing: {rel}')
meta=R/'project/part-51-55/metadata/YouTube_Title_Description_Tags_51-55.txt'
if meta.exists():
 text=meta.read_text(encoding='utf-8')
 m=re.search(r'TAGS \(YouTube tags field[^\n]*\)\n([^\n]+)',text)
 if m and len(m.group(1))>500:errors.append(f'tags field is {len(m.group(1))} chars (>500)')
 if 'https://youtu.be/uhzM38DsknQ?si=ZfWhOwefWUE4n8w0' not in text:errors.append('previous 45–50 link missing from metadata')
 if 'Part 51–55' not in text:errors.append('expected Part 51–55 title missing')
q=R/'project/part-51-55/qa/final_master_QA.json'
if q.exists():
 obj=json.loads(q.read_text(encoding='utf-8'))
 if obj.get('result')!='PASS':errors.append('master QA report is not PASS')
if list(R.rglob('*.zip')):errors.append('ZIP found; user requested no ZIP')
if errors:
 print('\n'.join('FAIL: '+e for e in errors));sys.exit(1)
print('PASS: required handoff docs/metadata/QA/assets present; no ZIP; tag and link checks passed.')
