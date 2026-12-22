#!/usr/bin/env python3
"""Local page that generates stills from the *user's browser* and saves them here.

The sandbox cannot reach image services, but the browser viewing the preview can. The page
(tools/web_gen_page.html) asks for the next missing picture (api/next), calls the service itself and
POSTs the result back, so it works through every option of the job without any clicks: first a couple
of scenes from each option so they can be compared, then every scene from the newest models, then the
rest. The same page is the gallery where favourites are picked.

  python tools/web_gen_server.py --port 8000 --job jobs/ch120.json
"""
import argparse
import io
import json
import shutil
import time
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from PIL import Image

import web_gen as W

PAGE = W.ROOT / 'tools/web_gen_page.html'
MAX_UPLOAD = 20 * 1024 * 1024
KINDS = ('horde', 'pollinations')  # services the page can drive by itself
SAMPLE_SCENES = 2    # every option makes these first
FIRST_GROUPS = 3     # then the options of the job's first groups (newest, XL) make all their scenes
MAX_ATTEMPTS = 3
LEASE_SECONDS = 180  # a task is reserved this long unless the tab keeps sending heartbeats
LEASES = {}          # task key -> (tab id, expiry), so two open tabs never make the same picture
THUMBS = {}          # image path -> (mtime, small jpeg)
ARGS = None


def job():
    return json.loads((W.WG / ARGS.job).read_text())  # reread each time so prompt edits apply live


def out_path(j, route_id, scene_id):
    return W.WG / j['out'] / route_id / f'{scene_id}.jpg'


def done_scenes(j, route_id):
    made = {path.stem for path in (W.WG / j['out'] / route_id).glob('*.jpg')}
    return [scene['id'] for scene in j['scenes'] if scene['id'] in made]


def choices(j):
    """The user's picks ({scene: route}) and the option asked to finish first."""
    path = W.WG / j['out'] / 'choices.json'
    return json.loads(path.read_text()) if path.exists() else {'picks': {}, 'first': ''}


def save_choices(j, data):
    path = W.WG / j['out'] / 'choices.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1) + '\n')


def task_for(j, route, index, scene, attempts=0):
    seed = int(scene.get('seed') or int(j.get('seed', 1)) + index) + 10000 * attempts  # a retry re-rolls
    scene = dict(scene, seed=seed)
    task = dict(key=f"{scene['id']}__{route['id']}", scene=scene['id'], seed=seed)
    if route['kind'] == 'horde':
        payload = W.horde_payload(j, dict(model=route['model'], scene=scene, seed=seed), route)
        payload['r2'] = False  # base64 in the status reply, so no cross-origin image download
        task['payload'] = payload
    else:
        task['prompt'] = W.scene_prompt(j, scene, route.get('style', 'nl'))[:1900]
    return task


def next_task(j, tab, kinds, skip):
    """Reserve the most useful missing picture for a tab, or None when there is nothing to do."""
    now = time.time()
    first = choices(j)['first']
    groups = list(dict.fromkeys(route.get('group') for route in j['browser']))[:FIRST_GROUPS]
    best = None
    for r_index, route in enumerate(j['browser']):
        if route['kind'] not in kinds or route['id'] in skip:
            continue
        results, done = W.load_results(j, route['id']), set(done_scenes(j, route['id']))
        for s_index, scene in enumerate(j['scenes']):
            key = f"{scene['id']}__{route['id']}"
            if scene['id'] in done or LEASES.get(key, ('', 0))[1] > now:
                continue
            last = results.get(key, {})
            attempts = last.get('attempts', 1) if last.get('status') == 'error' else 0
            if attempts >= MAX_ATTEMPTS:
                continue
            tier = (0 if route['id'] == first else 1 if s_index < SAMPLE_SCENES
                    else 2 if route.get('group') in groups else 3)
            rank = (tier, attempts, s_index, r_index)
            if best is None or rank < best[0]:
                best = (rank, route, s_index, scene, attempts, key)
    if best is None:
        return None
    _, route, index, scene, attempts, key = best
    LEASES[key] = (tab, now + LEASE_SECONDS)
    public = {k: v for k, v in route.items() if k != 'params'}
    return dict(route=public, task=task_for(j, route, index, scene, attempts))


def board(j):
    """Everything the gallery shows."""
    routes, done, failed = [], {}, {}
    for route in j['browser']:
        made = done_scenes(j, route['id'])
        if route['kind'] not in KINDS and not made:
            continue
        routes.append({k: route.get(k) for k in ('id', 'label', 'group', 'model', 'kind')})
        done[route['id']] = made
        errors = [entry.get('error', '') for key, entry in W.load_results(j, route['id']).items()
                  if entry.get('status') == 'error' and key.split('__')[0] not in made]
        if errors:
            failed[route['id']] = dict(count=len(errors), last=errors[-1][:200])
    data = choices(j)
    return dict(title=j.get('title') or j['job'], scenes=[scene['id'] for scene in j['scenes']], routes=routes,
                done=done, failed=failed, picks=data['picks'], first=data['first'])


def toggle_pick(j, route, scene):
    """Star or unstar one picture; a copy of the starred one is kept in <out>/picked/."""
    data = choices(j)
    copy = W.WG / j['out'] / 'picked' / f"{scene['id']}.jpg"
    if data['picks'].get(scene['id']) == route['id']:
        del data['picks'][scene['id']]
        copy.unlink(missing_ok=True)
    elif out_path(j, route['id'], scene['id']).exists():
        data['picks'][scene['id']] = route['id']
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(out_path(j, route['id'], scene['id']), copy)
    save_choices(j, data)
    return data['picks']


def forget_errors(j):
    for route in j['browser']:
        results = W.load_results(j, route['id'])
        kept = {key: entry for key, entry in results.items() if entry.get('status') != 'error'}
        if len(kept) != len(results):
            W.results_path(j, route['id']).write_text(json.dumps(kept, indent=1, ensure_ascii=False) + '\n')


def thumbnail(path):
    stamp = path.stat().st_mtime_ns
    cached = THUMBS.get(path)
    if not cached or cached[0] != stamp:
        image = Image.open(path).convert('RGB')
        image.thumbnail((480, 480), Image.LANCZOS)
        buffer = io.BytesIO()
        image.save(buffer, 'JPEG', quality=82)
        cached = THUMBS[path] = (stamp, buffer.getvalue())
    return cached[1]


def zip_bytes(paths):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w') as archive:  # stored, jpg does not compress further
        for path in paths:
            archive.write(path, path.name)
    return buffer.getvalue()


class Handler(BaseHTTPRequestHandler):
    server_version = 'web-gen/2.0'

    def log_message(self, fmt, *args):
        quiet = ('/api/next', '/api/beat', '/api/board', '/thumb/', '/img/')
        if ' 200 ' not in fmt % args or not any(part in fmt % args for part in quiet):
            print(time.strftime('%H:%M:%S'), fmt % args, flush=True)

    def reply(self, code, body, ctype='application/json', extra=()):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        for header in extra:
            self.send_header(*header)
        try:
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass  # the page was closed or reloaded mid-download

    def lookup(self, route_id, scene_id):
        """Only route and scene ids from the job file are ever used to build paths."""
        j = job()
        route = next((r for r in j['browser'] if r['id'] == route_id), None)
        scene = next((s for s in j['scenes'] if s['id'] == scene_id), None)
        return j, route, scene

    def do_GET(self):
        url = urlparse(self.path)
        path = url.path.strip('/')
        parts = path.split('/')
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        if path in ('', 'index.html'):
            return self.reply(200, PAGE.read_bytes(), 'text/html; charset=utf-8')
        if path == 'api/board':
            with W.LOCK:
                return self.reply(200, board(job()))
        if len(parts) == 3 and parts[0] in ('img', 'thumb'):
            j, route, scene = self.lookup(parts[1], parts[2][:-4])
            if route and scene and out_path(j, route['id'], scene['id']).exists():
                target = out_path(j, route['id'], scene['id'])
                return self.reply(200, thumbnail(target) if parts[0] == 'thumb' else target.read_bytes(), 'image/jpeg')
        if path == 'zip':  # ?route=<id> for one option, ?picked=1 for the favourites
            j, route, _ = self.lookup(query.get('route'), None)
            if route:
                name, files = route['id'], [out_path(j, route['id'], s) for s in done_scenes(j, route['id'])]
            else:
                name, files = 'pasand', sorted((W.WG / j['out'] / 'picked').glob('*.jpg'))
            if files:
                header = ('Content-Disposition', f"attachment; filename={j['job']}_{name}.zip")
                return self.reply(200, zip_bytes(files), 'application/zip', [header])
        return self.reply(404, {'error': 'not found'})

    def do_POST(self):
        # A custom header cannot be sent cross-site without a CORS preflight, which this server never
        # approves, so no other web page can write here.
        if self.headers.get('X-Manha') != '1':
            return self.reply(403, {'error': 'missing X-Manha header'})
        url = urlparse(self.path)
        action = url.path.strip('/')
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        tab = query.get('tab', '')
        length = int(self.headers.get('Content-Length') or 0)
        if not 0 <= length <= MAX_UPLOAD:
            return self.reply(400, {'error': 'bad size'})
        body = self.rfile.read(length)
        j, route, scene = self.lookup(query.get('route'), query.get('scene'))

        with W.LOCK:
            if action == 'api/next':
                kinds = [kind for kind in KINDS if kind == query.get('kind')]
                return self.reply(200, next_task(j, tab, kinds, set(query.get('skip', '').split(','))) or {})
            if action in ('api/beat', 'api/release'):
                for key, (owner, _) in list(LEASES.items()):
                    if owner == tab:
                        if action == 'api/beat':
                            LEASES[key] = (tab, time.time() + LEASE_SECONDS)
                        else:
                            del LEASES[key]
                return self.reply(200, {'ok': True})
            if action == 'retry':
                forget_errors(j)
                return self.reply(200, {'ok': True})
            if action == 'first':
                data = choices(j)
                data['first'] = route['id'] if route else ''
                save_choices(j, data)
                return self.reply(200, {'first': data['first']})
            if not route or not scene:
                return self.reply(400, {'error': 'unknown route or scene'})
            if action == 'pick':
                return self.reply(200, {'picks': toggle_pick(j, route, scene)})

            key = f"{scene['id']}__{route['id']}"
            if action == 'save':
                target = out_path(j, route['id'], scene['id'])
                try:
                    size = W.save_jpeg(body, target)
                except Exception as error:
                    return self.reply(400, {'error': f'not an image: {error}'})
                LEASES.pop(key, None)
                results = W.load_results(j, route['id'])
                results.pop(key, None)
                W.record(j, route['id'], results, key, status='ok', model=route.get('model', route['id']), size=size,
                         seconds=int(query.get('seconds') or 0), worker=query.get('worker') or None,
                         seed=query.get('seed'), file=str(target.relative_to(W.ROOT)))
                return self.reply(200, {'ok': True})
            if action == 'fail':
                LEASES.pop(key, None)
                results = W.load_results(j, route['id'])
                last = results.get(key, {})
                attempts = last.get('attempts', 1) + 1 if last.get('status') == 'error' else 1
                W.record(j, route['id'], results, key, status='error', model=route.get('model', route['id']),
                         error=body.decode('utf-8', 'replace')[:600], attempts=attempts,
                         at=time.strftime('%Y-%m-%d %H:%M:%S'))
                return self.reply(200, {'ok': True})
        return self.reply(404, {'error': 'not found'})


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # a grid of thumbnails arrives as a burst


def main():
    global ARGS
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--job', default='jobs/ch120.json')
    ARGS = parser.parse_args()
    print(f'serving {ARGS.job} on 0.0.0.0:{ARGS.port}', flush=True)
    Server(('0.0.0.0', ARGS.port), Handler).serve_forever()


if __name__ == '__main__':
    main()
