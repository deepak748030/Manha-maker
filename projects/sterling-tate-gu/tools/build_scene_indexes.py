#!/usr/bin/env python3
"""Flatten selected beat timing and scene prompt JSON into searchable CSV indexes."""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path

REPO=Path(__file__).resolve().parents[1]
DEFAULT_ROOT=Path('/home/user/output/sterling_part2')
TIMINGS={
 51:'ch051/rebuild_54style/chapter51_scene_timing_user_feedback.json',
 52:'ch052/rebuild_54style/chapter52_scene_timing.json',
 53:'ch053/rebuild_54style/chapter53_scene_timing_user_feedback.json',
 54:'ch054/chapter54_scene_timing.json',
 55:'ch055/chapter55_scene_timing.json',
}

def norm_scene(s):
    s=str(s).replace('scene_','')
    return s.zfill(3)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--root',default=str(DEFAULT_ROOT))
    ap.add_argument('--timing-out',default=str(REPO/'project/part-51-55/scene-data-index/scene_timing_index.csv'))
    ap.add_argument('--prompt-out',default=str(REPO/'project/part-51-55/scene-data-index/scene_prompt_index.csv'))
    args=ap.parse_args(); root=Path(args.root).resolve()
    timing_rows=[]
    for chapter,rel in TIMINGS.items():
        p=root/rel
        obj=json.loads(p.read_text(encoding='utf-8'))
        for beat in obj.get('beats',[]):
            scene=norm_scene(beat.get('scene',''))
            image=beat.get('image_file') or str(root/f'ch{chapter:03d}'/'frames'/f'scene_{scene}.png')
            audio=beat.get('audio_file','')
            timing_rows.append({'chapter':chapter,'scene':scene,'start_seconds':beat.get('start_seconds',''),'end_seconds':beat.get('end_seconds',''),'duration_seconds':beat.get('duration_seconds',beat.get('audio_duration_seconds','')),'narration_text':beat.get('text',''),'image_path_original':image,'audio_path_original':audio,'timing_source':rel,'image_exists':Path(image).is_file(),'audio_exists':Path(audio).is_file() if audio else False})
    out=Path(args.timing_out);out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(timing_rows[0].keys()));w.writeheader();w.writerows(timing_rows)
    prompt_rows=[]
    for chapter in range(51,56):
        chdir=root/f'ch{chapter:03d}'
        for p in sorted(chdir.rglob('*image_prompts*.json')):
            try:obj=json.loads(p.read_text(encoding='utf-8'))
            except Exception:continue
            style=obj.get('style','')
            for scene in obj.get('scenes',[]):
                prompt_rows.append({'chapter':chapter,'scene':norm_scene(scene.get('scene','')),'storybeat':scene.get('storybeat',''),'image_prompt':scene.get('image_prompt',''),'continuity_references':'; '.join(scene.get('continuity_references',[])),'shared_style':style,'prompt_source':p.relative_to(root).as_posix()})
    pout=Path(args.prompt_out);pout.parent.mkdir(parents=True,exist_ok=True)
    if prompt_rows:
        with pout.open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(prompt_rows[0].keys()));w.writeheader();w.writerows(prompt_rows)
    print(f'Wrote {len(timing_rows)} timing rows and {len(prompt_rows)} prompt rows.')
    if any(not r['image_exists'] for r in timing_rows):print('WARNING: some selected image paths are absent; check source-media transfer and manifest.')
    if any(r['audio_path_original'] and not r['audio_exists'] for r in timing_rows):print('WARNING: some audio paths are absent; check source-media transfer and manifest.')

if __name__=='__main__':main()
