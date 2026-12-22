#!/usr/bin/env python3
"""Local page that generates stills from the *user's browser* and saves them here.

The sandbox cannot reach image services, but the browser viewing the preview can: the page
(tools/web_gen_page.html) calls the chosen service directly and POSTs finished images back.
The job file lists the selectable options ("browser") and the scenes.

  python tools/web_gen_server.py --port 8000 --job jobs/ch120.json
"""
import argparse
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from PIL import Image

import web_gen as W

PAGE = W.ROOT / 'tools/web_gen_page.html'
MAX_UPLOAD = 20 * 1024 * 1024
ARGS = None


def job():
    return json.loads((W.WG / ARGS.job).read_text())  # reread each time so prompt edits apply live


def out_path(j, route_id, scene_id):
    return W.WG / j['out'] / route_id / f'{scene_id}.jpg'


def composite_png(j, scene):
    """One reference sheet for services that take a single image (kept under 512x512 for FLUX.2 klein)."""
    chars = scene['chars'][:4]
    size = 511 if len(chars) == 1 else 255
    tiles = [W.portrait(j, c, size) for c in chars]
    columns = min(2, len(tiles))
    rows = (len(tiles) + 1) // 2
    sheet = Image.new('RGB', (columns * size + columns - 1, rows * size + rows - 1), 'white')
    for i, tile in enumerate(tiles):
        sheet.paste(tile, ((i % 2) * (size + 1), (i // 2) * (size + 1)))
    return W.png_bytes(sheet)


def task_for(j, route, index, scene):
    seed = int(scene.get('seed') or int(j.get('seed', 1)) + index)  # per-scene seed = re-roll
    task = dict(key=f"{scene['id']}__{route['id']}", scene=scene['id'], seed=seed,
                refs=[f"ref/{c}.png" for c in scene['chars']])
    kind = route['kind']
    if kind == 'horde':
        payload = W.horde_payload(j, dict(model=route['model'], scene=scene, seed=task['seed']), route)
        payload['r2'] = False  # base64 in the status reply, so no cross-origin image download
        task.update(payload=payload, refs=[])
    elif kind == 'pollinations':
        task.update(prompt=W.scene_prompt(j, scene, route.get('style', 'nl'))[:1900], refs=[])
    elif route.get('refs') == 'composite':
        names = ', '.join(j['characters'][c]['name'] for c in scene['chars'])
        task.update(refs=[f"composite/{scene['id']}.png"], prompt=(
            f"The reference image shows, from left to right: {names}. Keep each person's face, hairstyle, hair "
            f"colour and clothes exactly as in the reference, and draw a full new scene (not the plain reference "
            f"background, not side-by-side portraits). " + W.prompt_for(j, scene, 'nl')))
    else:
        task.update(prompt=W.prompt_for(j, scene, 'nl', with_refs=True))
    return task


def state():
    """Every option with its progress; tasks are built only for the option the page opens."""
    j = job()
    routes = []
    for route in j['browser']:
        done = sum(out_path(j, route['id'], scene['id']).exists() for scene in j['scenes'])
        routes.append(dict({k: v for k, v in route.items() if k != 'params'}, done=done, total=len(j['scenes'])))
    return dict(job=j['job'], title=j.get('title'), width=j['width'], height=j['height'], routes=routes)


def route_tasks(j, route):
    results = W.load_results(j, route['id'])
    tasks = []
    for index, scene in enumerate(j['scenes']):
        task = task_for(j, route, index, scene)
        done = out_path(j, route['id'], scene['id']).exists()
        task['done'] = done
        task['image'] = f"img/{route['id']}/{scene['id']}.jpg" if done else None
        task['error'] = None if done else results.get(task['key'], {}).get('error')
        tasks.append(task)
    return tasks


class Handler(BaseHTTPRequestHandler):
    server_version = 'web-gen/1.0'

    def log_message(self, fmt, *args):
        if self.command != 'GET' or ' 200 ' not in fmt % args:
            print(time.strftime('%H:%M:%S'), fmt % args, flush=True)

    def reply(self, code, body, ctype='application/json'):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def lookup(self, route_id, scene_id):
        """Only route and scene ids from the job file are ever used to build paths."""
        j = job()
        route = next((r for r in j['browser'] if r['id'] == route_id), None)
        scene = next((s for s in j['scenes'] if s['id'] == scene_id), None)
        return j, route, scene

    def do_GET(self):
        path = urlparse(self.path).path.strip('/')
        parts = path.split('/')
        j = job()
        if path in ('', 'index.html'):
            return self.reply(200, PAGE.read_bytes(), 'text/html; charset=utf-8')
        if path == 'api/state':
            return self.reply(200, state())
        if path == 'api/tasks':
            wanted = parse_qs(urlparse(self.path).query).get('route', [''])[0]
            route = next((r for r in j['browser'] if r['id'] == wanted), None)
            if route:
                return self.reply(200, {'tasks': route_tasks(j, route)})
        if len(parts) == 2 and parts[0] == 'ref' and parts[1][:-4] in j['characters']:
            return self.reply(200, W.reference_png(j, parts[1][:-4]), 'image/png')
        if len(parts) == 2 and parts[0] == 'composite':
            scene = next((s for s in j['scenes'] if s['id'] == parts[1][:-4]), None)
            if scene:
                return self.reply(200, composite_png(j, scene), 'image/png')
        if len(parts) == 3 and parts[0] == 'img':
            j, route, scene = self.lookup(parts[1], parts[2][:-4])
            if route and scene and out_path(j, route['id'], scene['id']).exists():
                return self.reply(200, out_path(j, route['id'], scene['id']).read_bytes(), 'image/jpeg')
        return self.reply(404, {'error': 'not found'})

    def do_POST(self):
        url = urlparse(self.path)
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        j, route, scene = self.lookup(query.get('route'), query.get('scene'))
        length = int(self.headers.get('Content-Length') or 0)
        if not route or not scene or not 0 < length <= MAX_UPLOAD:
            return self.reply(400, {'error': 'unknown route/scene or bad size'})
        body = self.rfile.read(length)
        key = f"{scene['id']}__{route['id']}"
        action = url.path.strip('/')
        with W.LOCK:
            results = W.load_results(j, route['id'])
            if action == 'save':
                target = out_path(j, route['id'], scene['id'])
                try:
                    size = W.save_jpeg(body, target)
                except Exception as error:
                    return self.reply(400, {'error': f'not an image: {error}'})
                results.pop(key, None)
                W.record(j, route['id'], results, key, status='ok', model=route.get('model', route['id']),
                         size=size, seconds=int(query.get('seconds') or 0), worker=query.get('worker') or None,
                         seed=query.get('seed'),
                         file=str(target.relative_to(W.ROOT)))
                return self.reply(200, {'ok': True, 'image': f"img/{route['id']}/{scene['id']}.jpg"})
            if action == 'fail':
                message = body.decode('utf-8', 'replace')[:600]
                W.record(j, route['id'], results, key, status='error', model=route.get('model', route['id']),
                         error=message, at=time.strftime('%Y-%m-%d %H:%M:%S'))
                return self.reply(200, {'ok': True})
        return self.reply(404, {'error': 'not found'})


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # a grid of 50 thumbnails arrives as a burst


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
