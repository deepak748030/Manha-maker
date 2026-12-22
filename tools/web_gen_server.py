#!/usr/bin/env python3
"""Local page that generates stills from the *user's browser* and saves them here.

The sandbox cannot reach image services, but the browser viewing the preview can: the page
(tools/web_gen_page.html) calls the chosen service directly and POSTs finished images back.
The job file lists the selectable options ("browser") and the scenes.

  python tools/web_gen_server.py --port 8000 --job jobs/ch120.json

The Websites tab (/sites, tools/web_sites.js) is for websites that have no API: each one opens in a
frame inside the page with the scene's prompt and reference art; the user generates there and drops
the image back into the scene.
"""
import argparse
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from PIL import Image

import web_gen as W

PAGE = W.ROOT / 'tools/web_gen_page.html'
SITE_SCRIPT = W.ROOT / 'tools/web_sites.js'
SITES = W.ROOT / 'tools/image_sites.psv'
SITE_STATUS = W.WG / 'site_status.json'  # which websites worked for the user
SITE_FIELDS = ('domain', 'url', 'login', 'volume', 'limit', 'models', 'ref', 'per_prompt', 'checked', 'note', 'queue')
MANUAL = 'websites'  # results folder for images made on websites
SHORT_STYLES = ('Anime manhua style, clean line art, cel shading, one single full-frame scene.', 'Anime style.')
MAX_UPLOAD = 20 * 1024 * 1024
ARGS = None


def job():
    return json.loads((W.WG / ARGS.job).read_text())  # reread each time so prompt edits apply live


def out_path(j, route_id, scene_id):
    return W.WG / j['out'] / route_id / f'{scene_id}.jpg'


def composite_png(j, scene, px=0):
    """One reference sheet for services that take a single image (kept under 512x512 for FLUX.2 klein
    unless a bigger tile size `px` is asked for)."""
    chars = scene['chars'][:4]
    size = min(max(px, 128), 1024) if px else (511 if len(chars) == 1 else 255)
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


def sites():
    rows = (line.split('|') for line in SITES.read_text().splitlines() if line and not line.startswith('#'))
    return [dict(zip(SITE_FIELDS, row)) for row in rows]


def site_status():
    return json.loads(SITE_STATUS.read_text()) if SITE_STATUS.exists() else {}


def site_prompts(j, scene):
    """Plain sentences for a website prompt box, with and without the reference-image preface.
    Several sites cap the box at 800 characters, so long ones get the short style line."""
    names = [j['characters'][c]['name'] for c in scene['chars']]
    roles = ' '.join(f'Reference image {i} shows {name}.' for i, name in enumerate(names, 1))
    preface = f'{roles} Keep faces, hair and clothes exactly as in the reference; draw a new scene. '
    out = []
    for head in ('', preface):
        full = text = head + W.scene_prompt(j, scene, 'nl')
        for style in SHORT_STYLES:
            if len(text) > 800 and j.get('style_nl'):
                text = full.replace(j['style_nl'], style)
        out.append(text)
    return out


def sites_state():
    j = job()
    results = W.load_results(j, MANUAL)
    scenes = []
    for scene in j['scenes']:
        done = out_path(j, MANUAL, scene['id']).exists()
        saved = results.get(f"{scene['id']}__{MANUAL}", {}) if done else {}
        prompt, ref_prompt = site_prompts(j, scene)
        scenes.append(dict(id=scene['id'], prompt=prompt, ref_prompt=ref_prompt,
                           chars=[dict(id=c, name=j['characters'][c]['name']) for c in scene['chars']],
                           image=f"img/{MANUAL}/{scene['id']}.jpg" if done else None,
                           site=saved.get('site'), size=saved.get('size')))
    status = site_status()
    return dict(job=j['job'], negative=j.get('negative', ''), scenes=scenes,
                sites=[dict(s, status=status.get(s['domain'], '')) for s in sites()])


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
        if path in ('', 'index.html', 'sites'):
            return self.reply(200, PAGE.read_bytes(), 'text/html; charset=utf-8')
        if path == 'sites.js':
            return self.reply(200, SITE_SCRIPT.read_bytes(), 'text/javascript; charset=utf-8')
        if path == 'api/sites':
            return self.reply(200, sites_state())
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
                px = parse_qs(urlparse(self.path).query).get('px', ['0'])[0]
                return self.reply(200, composite_png(j, scene, int(px) if px.isdigit() else 0), 'image/png')
        if len(parts) == 3 and parts[0] == 'img':
            j, route, scene = self.lookup(parts[1], parts[2][:-4])
            folder = MANUAL if parts[1] == MANUAL else route and route['id']
            if folder and scene and out_path(j, folder, scene['id']).exists():
                return self.reply(200, out_path(j, folder, scene['id']).read_bytes(), 'image/jpeg')
        return self.reply(404, {'error': 'not found'})

    def post_site(self, action, query):
        """Manual mode: an image made on a website, or the user's verdict on a website."""
        domain = query.get('site')
        if domain != 'other' and domain not in {s['domain'] for s in sites()}:
            return self.reply(400, {'error': 'unknown site'})
        if action == 'site-status':
            verdict = query.get('status', '')
            if verdict not in ('ok', 'bad', ''):
                return self.reply(400, {'error': 'bad status'})
            with W.LOCK:
                status = site_status()
                status[domain] = verdict
                status = {k: v for k, v in sorted(status.items()) if v}
                SITE_STATUS.write_text(json.dumps(status, indent=1) + '\n')
            return self.reply(200, {'ok': True})
        j, _, scene = self.lookup(None, query.get('scene'))
        length = int(self.headers.get('Content-Length') or 0)
        if not scene or not 0 < length <= MAX_UPLOAD:
            return self.reply(400, {'error': 'unknown scene, or the file is empty or over 20 MB'})
        body = self.rfile.read(length)
        key = f"{scene['id']}__{MANUAL}"
        with W.LOCK:
            target = out_path(j, MANUAL, scene['id'])
            try:
                size = W.save_jpeg(body, target)
            except Exception as error:
                return self.reply(400, {'error': f'not an image: {error}'})
            W.record(j, MANUAL, W.load_results(j, MANUAL), key, status='ok', site=domain, size=size,
                     file=str(target.relative_to(W.ROOT)))
        return self.reply(200, {'ok': True, 'image': f"img/{MANUAL}/{scene['id']}.jpg", 'size': size})

    def do_POST(self):
        # The Websites tab frames third-party pages. A custom header cannot be sent cross-site without a
        # CORS preflight (which this server never approves), so they cannot post images or marks here.
        if self.headers.get('X-Manha') != '1':
            return self.reply(403, {'error': 'missing X-Manha header'})
        url = urlparse(self.path)
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path.strip('/') in ('save-site', 'site-status'):
            return self.post_site(url.path.strip('/'), query)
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
