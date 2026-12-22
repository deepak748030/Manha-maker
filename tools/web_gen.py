#!/usr/bin/env python3
"""Make manhua stills with free external image services, for side-by-side comparison.

Runs inside GitHub Actions (.github/workflows/web-image-gen.yml); the agent sandbox cannot reach
these services. Reads projects/<p>/web_gen/queue.txt (job files), writes JPEG stills plus one
results JSON per provider, and commits progress to the current branch.

  python tools/web_gen.py --provider aihorde|pollinations|hfspace|cloudflare
  python tools/web_gen.py --provider X --commit-only

Optional secrets (env): HORDE_API_KEY, HF_TOKEN, CF_ACCOUNT_ID, CF_API_TOKEN.
"""
import argparse
import base64
import io
import json
import os
import re
import subprocess
import threading
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / 'projects/adopted-fake-young-master'
WG = PROJECT / 'web_gen'
UA = 'manha-maker-web-gen/1.0 (+https://github.com/deepak748030/Manha-maker)'
DEADLINE = time.time() + float(os.environ.get('WEB_GEN_MAX_MINUTES', '75')) * 60

HORDE = 'https://aihorde.net/api/v2'
HORDE_MODELS = {
    # settings follow the Horde's official styles (AI-Horde-Styles) and hordelib's Anima test
    'Nova Flat XL': dict(sampler_name='k_euler_a', steps=25, cfg_scale=7, clip_skip=2, karras=False, style='tags'),
    'Anima-Turbo-v1.1': dict(sampler_name='k_euler', steps=8, cfg_scale=1, clip_skip=1, karras=False, style='tags',
                             extra='score_7, rating:safe'),
    'Z-Image-Turbo': dict(sampler_name='k_euler', steps=9, cfg_scale=1, karras=False, style='nl'),
    'Krea2-Turbo_fp8': dict(sampler_name='k_euler', steps=8, cfg_scale=1, karras=False, style='nl'),
    'Flux.1-Schnell fp8 (Compact)': dict(sampler_name='k_euler', steps=4, cfg_scale=1, karras=False, style='nl'),
}

PRINT_LOCK = threading.Lock()
LOCK = threading.RLock()  # guards result/image writes and git, so a commit never sees half-written files
LAST_PUSH = [0.0]


def log(*parts):
    with PRINT_LOCK:
        print(time.strftime('%H:%M:%S'), *parts, flush=True)


def slug(text):
    return re.sub(r'[^A-Za-z0-9]+', '-', text).strip('-').lower()


def load_jobs():
    queue = (WG / 'queue.txt').read_text().splitlines()
    names = [line.strip() for line in queue if line.strip() and not line.startswith('#')]
    return [json.loads((WG / name).read_text()) for name in names]


def results_path(job, provider):
    return WG / job['out'] / 'results' / f"{job['job']}__{provider}.json"


def load_results(job, provider):
    path = results_path(job, provider)
    return json.loads(path.read_text()) if path.exists() else {}


def record(job, provider, results, key, **data):
    with LOCK:
        results.setdefault(key, {}).update(data)
        path = results_path(job, provider)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(results, indent=1, ensure_ascii=False) + '\n')
    log(f"[{provider}] {key}: {data.get('status')} {data.get('error', '')}".rstrip())


def save_jpeg(raw, path):
    image = Image.open(io.BytesIO(raw)).convert('RGB')
    with LOCK:
        path.parent.mkdir(parents=True, exist_ok=True)
        image.save(path, 'JPEG', quality=92)
    return f'{image.width}x{image.height}'


def reference_png(job, char_id, limit=768):
    """Full anchor image, downscaled for upload."""
    image = Image.open(PROJECT / job['characters'][char_id]['ref']).convert('RGB')
    image.thumbnail((limit, limit), Image.LANCZOS)
    return png_bytes(image)


def portrait(job, char_id, size):
    """Centre-square crop of the anchor (head and shoulders), resized to size x size."""
    image = Image.open(PROJECT / job['characters'][char_id]['ref']).convert('RGB')
    side = min(image.size)
    left, top = (image.width - side) // 2, (image.height - side) // 2
    return image.crop((left, top, left + side, top + side)).resize((size, size), Image.LANCZOS)


def png_bytes(image):
    buf = io.BytesIO()
    image.save(buf, 'PNG')
    return buf.getvalue()


def prompt_for(job, scene, style, with_refs=False):
    chars = [job['characters'][c] for c in scene['chars']]
    if style == 'tags':
        people = ', '.join(c['tags'] for c in chars)
        return f"masterpiece, best quality, {scene['tags']}, {people}, {job['style_tags']} ### {job['negative']}"
    people = ' '.join(f"{c['name']} is {c['desc']}." for c in chars)
    text = f"{scene['nl']} {people} {job['style_nl']}"
    if with_refs:
        roles = ' '.join(f"Reference image {i} shows {c['name']}." for i, c in enumerate(chars, 1))
        text = (f"{roles} Keep each person's face, hairstyle, hair colour and clothes exactly as in their "
                f"reference image, and draw a full new scene (not the plain reference background). {text}")
    return text


def scene_prompt(job, scene, style):
    """Prompt in the dialect of one model family. Jobs with hand-written scene prompts expand
    {char_id} placeholders into that character's look; other jobs build the prompt from parts."""
    if 'prompt' not in scene:
        return prompt_for(job, scene, style)
    chars = job['characters']
    if style == 'tags':  # booru tags for CLIP models (SD 1.5 / SDXL)
        body = scene['tags'].format(**{key: char['tags'] for key, char in chars.items()})
        return f"{job['tags_prefix']}, {scene['count']}, {body}, {job['tags_suffix']} ### {job['negative']}"
    body = scene['prompt'].format(**{key: char['nl'] for key, char in chars.items()})
    if style == 'anima':  # quality tags, then sentences
        return f"{job['prompt_prefix']}, {scene['count']}. {body} {job['style_nl']} ### {job['negative']}"
    if style == 'sana':  # keep the art style first, otherwise Sana drifts to photos
        return f"{job['style_nl']} {body}"
    return f"{body} {job['style_nl']}"  # sentences only: FLUX, Z-Image, Krea2


def build_tasks(job, provider, cfg):
    tasks = []
    models = cfg.get('models') or [provider]
    only = set(cfg.get('scenes') or [])
    for model in models:
        for index, scene in enumerate(job['scenes']):
            if only and scene['id'] not in only:
                continue
            folder = slug(model) if provider == 'aihorde' else provider
            tasks.append(dict(
                key=f"{scene['id']}__{slug(model)}", model=model, scene=scene,
                seed=int(job.get('seed', 1)) + index,
                out=WG / job['out'] / folder / f"{scene['id']}.jpg"))
    return tasks


def commit_progress(job, provider, force=False):
    branch = os.environ.get('BRANCH')
    if not (os.environ.get('GITHUB_ACTIONS') and branch):
        return
    with LOCK:
        if not force and time.time() - LAST_PUSH[0] < 150:
            return
        run = lambda *args: subprocess.run(['git', *args], cwd=ROOT).returncode
        run('add', '-f', '--', str((WG / job['out']).relative_to(ROOT)))
        if run('diff', '--cached', '--quiet') != 0:
            run('commit', '-q', '-m', f"[{job.get('session_key', 'web-gen')}] web_gen {job['job']} {provider}: results")
        for attempt in range(6):
            if (run('pull', '--rebase', '--autostash', '-q', 'origin', branch) == 0
                    and run('push', '-q', 'origin', f'HEAD:{branch}') == 0):
                break
            run('rebase', '--abort')
            time.sleep(8 * (attempt + 1))
        else:
            print(f'::warning title={provider}::could not push results', flush=True)
        LAST_PUSH[0] = time.time()


# ---------------------------------------------------------------- AI Horde

def horde_headers():
    return {'apikey': os.environ.get('HORDE_API_KEY') or '0000000000',
            'Client-Agent': 'manha-maker-web-gen:1.0:github.com/deepak748030/Manha-maker'}


def horde_payload(job, task, route=None):
    route = route or {}
    if 'params' in route:  # catalogue entry with its own settings
        settings, style, extra = dict(route['params']), route['style'], ''
    else:
        settings = dict(HORDE_MODELS[task['model']])
        style, extra = settings.pop('style'), settings.pop('extra', '')
    prompt = scene_prompt(job, task['scene'], style)
    if extra and 'prompt' not in task['scene']:
        prompt = f'{extra}, {prompt}'
    payload = dict(
        prompt=prompt,
        params=dict(width=int(route.get('width', job['width'])), height=int(route.get('height', job['height'])),
                    n=1, seed=str(task['seed']), **settings),
        models=[task['model']], nsfw=False, censor_nsfw=True, trusted_workers=False,
        slow_workers=True, r2=True, shared=True,
        allow_downgrade=True)  # anonymous users have no kudos: let the Horde fit the size instead of refusing
    return payload


def horde_task(job, results, task):
    started = time.time()
    key = task['key']
    request_id, payload = None, None
    resubmits = 0
    while time.time() < DEADLINE:
        if request_id is None:
            try:
                payload = horde_payload(job, task)
                response = requests.post(f'{HORDE}/generate/async', json=payload, headers=horde_headers(), timeout=90)
                body = response.json()
            except (requests.RequestException, ValueError) as error:
                log(f'[aihorde] {key}: submit error {error}')
                time.sleep(20)
                continue
            if response.status_code == 202:
                request_id = body['id']
                log(f"[aihorde] {key}: queued kudos={body.get('kudos')} {body.get('warnings') or ''}")
            elif response.status_code == 429:
                time.sleep(30)
                continue
            else:
                record(job, 'aihorde', results, key, status='error', model=task['model'],
                       error=f"HTTP {response.status_code} {body.get('rc', '')} {body.get('message', '')}"[:400])
                return
        time.sleep(15)
        try:
            response = requests.get(f'{HORDE}/generate/check/{request_id}', headers=horde_headers(), timeout=60)
            if response.status_code == 404:
                resubmits += 1
                if resubmits > 2:
                    record(job, 'aihorde', results, key, status='error', model=task['model'], error='request expired 3 times')
                    return
                request_id = None
                continue
            check = response.json()
        except (requests.RequestException, ValueError) as error:
            log(f'[aihorde] {key}: check error {error}')
            continue
        if check.get('faulted'):
            record(job, 'aihorde', results, key, status='error', model=task['model'], error='faulted by horde')
            return
        if not check.get('is_possible', True) and time.time() - started > 600:
            requests.delete(f'{HORDE}/generate/status/{request_id}', headers=horde_headers(), timeout=60)
            record(job, 'aihorde', results, key, status='error', model=task['model'], error='no worker can serve it')
            return
        if check.get('done'):
            try:
                status = requests.get(f'{HORDE}/generate/status/{request_id}', headers=horde_headers(), timeout=60).json()
                gen = status['generations'][0]
                img = gen['img']
                raw = requests.get(img, timeout=120).content if img.startswith('http') else base64.b64decode(img)
                size = save_jpeg(raw, task['out'])
            except Exception as error:  # record and move on; one bad download must not stop the batch
                record(job, 'aihorde', results, key, status='error', model=task['model'], error=str(error)[:400])
                return
            record(job, 'aihorde', results, key, status='ok', model=task['model'], seed=task['seed'],
                   seconds=round(time.time() - started), size=size, worker=gen.get('worker_name'),
                   censored=gen.get('censored'), file=str(task['out'].relative_to(ROOT)), prompt=payload['prompt'])
            commit_progress(job, 'aihorde')
            return
    if request_id:
        requests.delete(f'{HORDE}/generate/status/{request_id}', headers=horde_headers(), timeout=60)
    record(job, 'aihorde', results, key, status='timeout', model=task['model'], error='deadline reached while queued')


def run_aihorde(job, cfg, tasks, results):
    def worker(args):
        index, task = args
        time.sleep(min(index, 3) * 3)
        horde_task(job, results, task)
    with ThreadPoolExecutor(max_workers=int(cfg.get('parallel', 4))) as pool:
        list(pool.map(worker, enumerate(tasks)))


# ---------------------------------------------------------------- Pollinations (keyless classic API)

def run_pollinations(job, cfg, tasks, results):
    last = 0.0
    for task in tasks:
        started = time.time()
        prompt = prompt_for(job, task['scene'], 'nl')[:1900]
        url = 'https://image.pollinations.ai/prompt/' + urllib.parse.quote(prompt, safe='')
        params = dict(width=1024, height=576, seed=task['seed'], nologo='true', safe='true')
        error = 'deadline'
        for attempt in range(5):
            if time.time() > DEADLINE:
                break
            time.sleep(max(0.0, 47 - (time.time() - last)))  # documented limit: 1 image per 45 s per IP
            try:
                response = requests.get(url, params=params, timeout=240, headers={'User-Agent': UA})
            except requests.RequestException as exc:
                error, last = str(exc)[:300], time.time()
                continue
            last = time.time()
            if response.status_code == 200 and response.headers.get('content-type', '').startswith('image/'):
                size = save_jpeg(response.content, task['out'])
                record(job, 'pollinations', results, task['key'], status='ok', model='pollinations-classic',
                       seed=task['seed'], seconds=round(time.time() - started), size=size,
                       file=str(task['out'].relative_to(ROOT)), prompt=prompt)
                error = None
                break
            error = f'HTTP {response.status_code} {response.text[:200]}'
            if response.status_code in (402, 429):
                time.sleep(int(response.headers.get('retry-after') or 60))
        if error:
            record(job, 'pollinations', results, task['key'], status='error', model='pollinations-classic', error=error)


# ---------------------------------------------------------------- Hugging Face ZeroGPU Space (reference images)

def run_hfspace(job, cfg, tasks, results):
    from gradio_client import Client, handle_file

    space = cfg.get('space', 'black-forest-labs/FLUX.2-klein-4B')
    token = os.environ.get('HF_TOKEN') or None
    try:
        try:
            client = Client(space, token=token, verbose=False)
        except TypeError:
            client = Client(space, hf_token=token, verbose=False)
    except Exception as error:
        for task in tasks:
            record(job, 'hfspace', results, task['key'], status='error', model=space, error=f'connect: {error}'[:400])
        return
    refdir = Path('/tmp/web_gen_refs')
    refdir.mkdir(exist_ok=True)
    blocked = None
    for task in tasks:
        if blocked:
            record(job, 'hfspace', results, task['key'], status='skipped', model=space, error=blocked)
            continue
        started = time.time()
        images = []
        for char_id in task['scene']['chars'][:4]:
            path = refdir / f'{char_id}.png'
            path.write_bytes(reference_png(job, char_id))
            images.append({'image': handle_file(str(path)), 'caption': None})
        prompt = prompt_for(job, task['scene'], 'nl', with_refs=True)
        try:
            output = client.predict(
                prompt=prompt, input_images=images, mode_choice='Distilled (4 steps)', seed=task['seed'],
                randomize_seed=False, width=1024, height=576, num_inference_steps=4, guidance_scale=1.0,
                prompt_upsampling=False, api_name='/infer')
            image = output[0]
            path = image if isinstance(image, str) else image['path']
            size = save_jpeg(Path(path).read_bytes(), task['out'])
            record(job, 'hfspace', results, task['key'], status='ok', model=space, seed=task['seed'],
                   seconds=round(time.time() - started), size=size,
                   file=str(task['out'].relative_to(ROOT)), prompt=prompt)
        except Exception as error:
            message = f'{type(error).__name__}: {error}'[:400]
            record(job, 'hfspace', results, task['key'], status='error', model=space, error=message)
            if 'quota' in message.lower():
                blocked = 'daily anonymous ZeroGPU quota exhausted'


# ---------------------------------------------------------------- Cloudflare Workers AI (reference images)

def run_cloudflare(job, cfg, tasks, results):
    account = os.environ.get('CF_ACCOUNT_ID', '').strip()
    token = os.environ.get('CF_API_TOKEN', '').strip()
    model = cfg.get('model', '@cf/black-forest-labs/flux-2-klein-4b')
    if not account or not token:
        for task in tasks:
            record(job, 'cloudflare', results, task['key'], status='skipped', model=model,
                   error='CF_ACCOUNT_ID / CF_API_TOKEN repository secrets are not set')
        return
    url = f'https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{model}'
    width, height = int(cfg.get('width', job['width'])), int(cfg.get('height', job['height']))
    for task in tasks:
        if time.time() > DEADLINE:
            break
        started = time.time()
        prompt = prompt_for(job, task['scene'], 'nl', with_refs=True)
        fields = [('prompt', (None, prompt)), ('width', (None, str(width))),
                  ('height', (None, str(height))), ('seed', (None, str(task['seed'])))]
        for i, char_id in enumerate(task['scene']['chars'][:4]):
            # Cloudflare needs every input image below 512x512
            fields.append((f'input_image_{i}', (f'ref{i}.png', png_bytes(portrait(job, char_id, 511)), 'image/png')))
        try:
            response = requests.post(url, headers={'Authorization': f'Bearer {token}'}, files=fields, timeout=240)
            body = response.json()
            if not (response.ok and body.get('success', True)):
                raise RuntimeError(f"HTTP {response.status_code} {json.dumps(body.get('errors'))[:300]}")
            raw = base64.b64decode(body['result']['image'])
            size = save_jpeg(raw, task['out'])
        except Exception as error:
            record(job, 'cloudflare', results, task['key'], status='error', model=model, error=str(error)[:400])
            continue
        record(job, 'cloudflare', results, task['key'], status='ok', model=model, seed=task['seed'],
               seconds=round(time.time() - started), size=size,
               file=str(task['out'].relative_to(ROOT)), prompt=prompt)
        commit_progress(job, 'cloudflare')


RUNNERS = {'aihorde': run_aihorde, 'pollinations': run_pollinations,
           'hfspace': run_hfspace, 'cloudflare': run_cloudflare}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--provider', required=True, choices=sorted(RUNNERS))
    parser.add_argument('--commit-only', action='store_true')
    args = parser.parse_args()
    for job in load_jobs():
        cfg = job['providers'].get(args.provider)
        if cfg is None:
            continue
        if not args.commit_only:
            results = load_results(job, args.provider)
            tasks = [t for t in build_tasks(job, args.provider, cfg)
                     if results.get(t['key'], {}).get('status') != 'ok']
            log(f"{job['job']} {args.provider}: {len(tasks)} task(s)")
            if tasks:
                RUNNERS[args.provider](job, cfg, tasks, results)
            done = sum(1 for r in results.values() if r.get('status') == 'ok')
            print(f"::notice title={args.provider} {job['job']}::{done} ok of {len(results)} attempted", flush=True)
        commit_progress(job, args.provider, force=True)


if __name__ == '__main__':
    main()
