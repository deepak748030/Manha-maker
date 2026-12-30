"""Pack a researched draft JSON into the four chapter planning files under chapters/<n>/planning/.

Run from repo root: python tools/pack_planning.py chapters/<n>_draft.json [project_id]
Default project is adopted-fake-young-master (legacy chapters/<n>/planning output).
New-project example: python tools/pack_planning.py projects/female-novel-prodigal/chapters/<NNN>_draft.json female-novel-prodigal
Draft schema: chapter, title, source[], listing, design, split (optional beats on source[0]),
wardrobe{} (extra id->lock strings), blocks[10]{geography,props}, beats[50]{cast,hi,pos?}.
Never pads or truncates: exactly 50 beats required. No Chinese script in any output.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAST_FILE = ROOT / 'projects/adopted-fake-young-master/characters/cast.json'

CAMERAS = ['establishing wide', 'medium two-shot', 'close reaction', 'over-the-shoulder', 'detail insert']
MOTION = ['gentle push toward focal expression', 'hold on final syllable']
SOURCE_STATUS = 'Hindi adaptation of text on unofficial public-reader page; publisher not independently verified; visual staging inferred'
PROMPT_HEAD = ('16:9 modern urban manhua, precise near-black ink and restrained two-step cel shading. '
               '{geo}; preserve the listed scene geography. {cam}; show only {cast}; positions {pos}. '
               'Identity/wardrobe locks: {locks}. Props: {props}. '
               'Depict this narration wordlessly through expression and gaze: {hi}. '
               'No readable writing, logos, captions, speech bubbles, extra people, or invented props. '
               'Keep injuries and violence non-graphic; no blood or close injury detail. '
               'All staging provisional; verify exact character anchors and source continuity before any future rendering.')

PROJECTS = {
    'adopted-fake-young-master': {
        'cast_file': ROOT / 'projects/adopted-fake-young-master/characters/cast.json',
        'prompt_head': PROMPT_HEAD,
        'out_root': ROOT / 'chapters',
        'source_status': SOURCE_STATUS,
    },
    'female-novel-prodigal': {
        'cast_file': ROOT / 'projects/female-novel-prodigal/characters/cast.json',
        'prompt_head': ('16:9 ancient Chinese historical manhua, precise near-black ink and restrained two-step cel shading. '
                        '{geo}; preserve the listed scene geography. {cam}; show only {cast}; positions {pos}. '
                        'Identity/wardrobe locks: {locks}. Props: {props}. '
                        'Depict this narration wordlessly through expression and gaze: {hi}. '
                        'No readable writing, logos, captions, speech bubbles, extra people, or invented props. '
                        'Keep injuries and violence non-graphic; no blood or close injury detail. '
                        'All staging provisional; verify exact character anchors and source continuity before any future rendering.'),
        'out_root': ROOT / 'projects/female-novel-prodigal/chapters',
        'source_status': 'Hindi adaptation of text on QQ Reading public reader page (book 54298969); publisher not independently verified; visual staging inferred',
    },
}

WARDROBE = {
    'su_xun': 'registered baseline: young adult, tousled black hair, black hoodie, dark trousers; retain exact approved identity; do not add accessories',
    'su_muyan': 'registered/provisional identity only; source wardrobe unspecified; do not invent costume details',
    'su_bainian': 'registered provisional identity; source wardrobe unspecified; do not invent costume details',
    'su_wanqing': 'registry baseline: warm brown waves, star earrings, sage cardigan; preserve these locks',
    'su_xinrou': 'registry baseline: chestnut low pearl bun, navy blazer, ivory blouse; preserve these locks',
    'su_qingxia': 'registry baseline: burgundy side-part waves, silver star drops, lavender blazer, white top and trousers; preserve these locks',
    'su_qiming': 'registered provisional identity only; exact scene wardrobe beyond registry remains unspecified',
    'qin_xinlan': 'registered/provisional identity only; source wardrobe unspecified; do not invent costume details',
    'su_wen': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'gu_qingwan': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'gu_tianwei': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details; seated in wheelchair',
    'gu_pingsheng': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'tang_shanhe': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'tang_shuyu': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'tang_chengye': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'liao_fengchun': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'han_father': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'han_mother': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'han_mingyu': 'registered provisional identity; source says suit at hotel, exact design unspecified',
    'liu_zhichuang': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'tang_liye': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'wushou_daoshi': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'gu_yongnian': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'gu_haibo': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'qin_yue': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'gu_qingyu': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'wu_antai': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'wu_deqiang': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'wu_youcai': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'wu_tengfei': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'lead_officer': 'registry baseline: navy uniform, bareheaded',
    'wu_qian': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'wu_driver': 'registered provisional identity; suited chauffeur per source staging; exact design unspecified',
    'wu_bodyguard': 'registered provisional identity; dark suit per source staging; exact design unspecified',
    'gaoli': 'registered provisional identity; burly middle-aged man, scarred face per source; do not add costume details',
    'baoge': 'registered provisional identity; long coat per source staging; exact design unspecified',
    'baoge_thug': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'wu_er_shao': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
    'gang_reporter': 'registered provisional identity only; source wardrobe unspecified; do not invent costume details',
}


def auto_positions(cast):
    n = len(cast)
    if n == 1:
        return {cast[0]: 'center'}
    if n == 2:
        return {cast[0]: 'left', cast[1]: 'right'}
    if n == 3:
        return {cast[0]: 'left', cast[1]: 'center', cast[2]: 'right'}
    half = (n + 1) // 2
    return {c: ('left group' if i < half else 'right group') for i, c in enumerate(cast)}


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    project_id = sys.argv[2] if len(sys.argv) == 3 else 'adopted-fake-young-master'
    cfg = PROJECTS.get(project_id)
    if cfg is None:
        sys.exit(f'Unknown project: {project_id}; known: {sorted(PROJECTS)}')
    draft = json.loads(Path(sys.argv[1]).read_text())
    n = draft['chapter']
    beats_raw = draft['beats']
    if len(beats_raw) != 50 or len(draft['blocks']) != 10:
        sys.exit(f'Chapter {n}: need exactly 50 beats and 10 blocks, got {len(beats_raw)} and {len(draft["blocks"])}')
    cast = json.loads(cfg['cast_file'].read_text())['cast']
    split = draft.get('split', len(beats_raw) if len(draft['source']) == 1 else 0)
    wardrobe = dict(WARDROBE)
    wardrobe.update(draft.get('wardrobe', {}))
    elapsed = 0
    beats = []
    sections = []
    for i, (raw, block) in enumerate(zip(beats_raw, [b for b in draft['blocks'] for _ in range(5)]), 1):
        key = f'{i:02}'
        scene = f'ch{n}_s{key}'
        hi = raw['hi'].strip()
        cast_i = raw['cast']
        if not hi or not cast_i:
            sys.exit(f'Chapter {n} beat {i}: empty narration or cast')
        unknown = [c for c in cast_i if c not in cast]
        if unknown:
            sys.exit(f'Chapter {n} beat {i}: cast not in cast.json: {unknown}')
        if len(draft['source']) > 1 and split and not (0 < split < 50):
            sys.exit('split must index inside 1..49 for multi-source chapters')
        url = draft['source'][0] if i <= split else draft['source'][-1]
        positions = raw.get('pos') or auto_positions(cast_i)
        missing = [c for c in cast_i if not positions.get(c)]
        if missing:
            sys.exit(f'Chapter {n} beat {i}: missing positions for {missing}')
        outfits = {c: wardrobe[c] for c in cast_i if c in wardrobe}
        if len(outfits) != len(cast_i):
            sys.exit(f'Chapter {n} beat {i}: wardrobe missing for {[c for c in cast_i if c not in wardrobe]}')
        camera = CAMERAS[(i - 1) % 5]
        prompt = cfg['prompt_head'].format(
            geo=block['geography'], cam=camera, cast=', '.join(cast_i),
            pos=json.dumps(positions, ensure_ascii=False),
            locks='; '.join(f'{c}: {outfits[c]}' for c in cast_i),
            props=block['props'], hi=hi)
        duration = max(3, round(len(hi.split()) / 2.55 + 0.7))
        if not isinstance(duration, int) or duration <= 0:
            sys.exit(f'Chapter {n} beat {i}: bad duration')
        beat = {'cast': cast_i, 'action': hi, 'narration_hi': hi,
                'source_status': cfg['source_status'], 'url': url, 'camera': camera,
                'geography': block['geography'], 'positions': positions, 'outfits': outfits,
                'props': block['props'], 'motion': list(MOTION), 'prompt': prompt,
                'beat_id': 'b' + key, 'scene_id': scene, 'image_path': f'scenes/{scene}.jpg',
                'audio_path': f'audio/b{key}.wav', 'start_sec': elapsed,
                'end_sec': elapsed + duration, 'target_duration_sec': duration}
        beats.append(beat)
        sections.append(f'### b{key} · {elapsed}–{elapsed + duration}s · {scene}\n\n{hi}\n\n{camera} · {block["geography"]} · {block["props"]}')
        elapsed += duration
    meta = {k: draft[k] for k in ('chapter', 'title', 'source', 'listing', 'design')}
    meta.update(status='preproduction', scene_count=len(beats), total_target_sec=elapsed,
                images_generated=0, timing='estimated, no audio')
    texts = [json.dumps(x, ensure_ascii=False, indent=2) for x in (dict(meta, beats=beats), meta)]
    texts.append('\n\n'.join(b['narration_hi'] for b in beats))
    texts.append('\n\n'.join([f'# {n} · {meta["title"]}', f'{len(beats)} stills · {elapsed}s estimated, no audio',
                              *meta['source'], meta['listing'], *sections]))
    folder = cfg['out_root'] / str(n) / 'planning'
    if folder.exists():
        sys.exit(f'Existing chapter protected: {folder}; audit instead of overwriting')
    folder.mkdir(parents=True)
    names = [f'chapter{n}_beats.json', f'chapter{n}_preproduction_status.json',
             f'Chapter_{n}_Hindi_Narration.txt', f'Chapter_{n}_BeatSync_Summary.md']
    for name, text in zip(names, texts):
        path = folder / name
        path.write_text(text + '\n')
        data = path.read_bytes()
        print(path.relative_to(ROOT), len(data), hashlib.md5(data).hexdigest())
    print(f'chapter {n}: {len(beats)} beats, {elapsed}s, 4 files packed')


if __name__ == '__main__':
    main()
