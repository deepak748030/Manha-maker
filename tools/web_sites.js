// Websites tab of the Image Lab (module, loaded by web_gen_page.html). Each site opens inside the page;
// the user generates there and gives the picture back, which is saved for the selected scene.
const AUTO = { 'pollinations.ai': 'pollinations-sana', 'aihorde.net': 'anima-turbo-v1-1' };  // run with Start instead
const EMBED = { 'huggingface.co': 'https://black-forest-labs-flux-2-klein-4b.hf.space' };  // the Space's embed address
const VOLUME = { unlimited: 'unlimited*', high: 'high limit*', medium: 'medium limit', low: 'kam limit', unknown: 'limit pata nahi' };
const CHECKED = { tested: 'test kiya', opened: 'page padha', own: 'sirf search snippet', listing: 'doosri site ka dawa' };
const RANK = { unlimited: 0, high: 1, medium: 2, unknown: 3, low: 4 };
const SEEN = { tested: 0, opened: 1, own: 2, listing: 3 };
const FILTERS = ['ws-search', 'ws-onlyBig', 'ws-noQueue', 'ws-onlyRef', 'ws-noBad'];

const $ = selector => document.querySelector(selector);
const view = $('#sitesView');
const frame = $('#ws-frame');

let data = null;
let loading = null;
let current = 0;     // scene index
let domain = null;   // website in the frame

function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

function stored(key, value) {
  try {
    if (value === undefined) return localStorage.getItem('manha-sites-' + key);
    localStorage.setItem('manha-sites-' + key, value);
  } catch { /* private mode */ }
  return null;
}

const scene = () => data.scenes[current];
const site = () => data.sites.find(s => s.domain === domain);
const short = id => id.replace(/^.*_s/, '');
const promptText = () => ($('#ws-useRef').checked ? scene().ref_prompt : scene().prompt);
const say = text => { $('#ws-message').textContent = text; };
const post = (url, body) => fetch(url, { method: 'POST', headers: { 'X-Manha': '1' }, body });

/* execCommand first: it also works inside the preview frame, where the clipboard API may be blocked. */
function copy(text, done) {
  const box = el('textarea', { value: text });
  Object.assign(box.style, { position: 'fixed', opacity: '0' });
  document.body.append(box);
  box.select();
  let ok = false;
  try { ok = document.execCommand('copy'); } catch { /* fall through */ }
  box.remove();
  if (ok) return say(done);
  const failed = () => say('Copy nahi hua: prompt box se haath se copy karo.');
  if (navigator.clipboard) navigator.clipboard.writeText(text).then(() => say(done), failed);
  else failed();
}

const copyPrompt = () => copy(promptText(), `Scene ${short(scene().id)} ka prompt copy ho gaya. Site ke box mein paste karo, 16:9 chuno.`);

/* ---------- scenes ---------- */
function showScene() {
  const s = scene();
  stored('scene', s.id);
  $('#ws-title').textContent = `Scene ${short(s.id)}`;
  $('#ws-prompt').value = promptText();
  $('#ws-length').textContent = `${promptText().length} characters`;
  const refs = s.chars.map(c => el('a', { href: `ref/${c.id}.png`, download: `${c.id}.png` },
    el('img', { src: `ref/${c.id}.png`, alt: c.name }), `⬇ ${c.name}`));
  if (s.chars.length > 1) {
    refs.push(el('a', { href: `composite/${s.id}.png?px=768`, download: `${s.id}_refs.png` },
      el('img', { src: `composite/${s.id}.png`, alt: 'sab ek image mein' }), '⬇ sab ek mein'));
  }
  $('#ws-refs').replaceChildren(...refs);
  $('#ws-preview').hidden = !s.image;
  if (s.image) {
    $('#ws-previewImage').src = s.image;
    const [w, h] = (s.size || '').split('x').map(Number);
    const odd = w && h && Math.abs(w / h - 16 / 9) > 0.25;
    $('#ws-previewText').replaceChildren(`${s.size || ''} · ${s.site || ''}`,
      odd ? el('span', { className: 'warn', textContent: ' · ⚠ 16:9 nahi hai' }) : '');
  }
  [...$('#ws-scenes').children].forEach((button, i) => {
    button.classList.toggle('current', i === current);
    button.classList.toggle('done', Boolean(data.scenes[i].image));
  });
  $('#ws-progress').textContent = `${data.scenes.filter(x => x.image).length} / ${data.scenes.length} ban chuki`;
}

function selectScene(index) {
  current = (index + data.scenes.length) % data.scenes.length;
  say('');
  showScene();
}

async function upload(file) {
  if (!file || !data) return;
  const target = scene();
  const source = domain || 'other';
  say(`Scene ${short(target.id)} save ho rahi hai…`);
  try {
    const response = await post('save-site?' + new URLSearchParams({ scene: target.id, site: source }), file);
    const out = await response.json();
    if (!response.ok) throw new Error(out.error);
    Object.assign(target, { image: `${out.image}?t=${Date.now()}`, size: out.size, site: source });
    const after = data.scenes.findIndex((x, i) => !x.image && i > current);
    const next = after >= 0 ? after : data.scenes.findIndex(x => !x.image);
    if (next >= 0 && target === scene()) current = next;
    showScene();
    say(next >= 0 ? `Scene ${short(target.id)} save ho gayi ✓ Ab scene ${short(data.scenes[next].id)}: prompt copy karo.`
      : `Scene ${short(target.id)} save ho gayi ✓ Saari ban gayi! Chat mein "ho gaya" likh do.`);
  } catch (error) {
    say(`Save nahi hui: ${error.message}`);
  }
}

/* ---------- websites ---------- */
function visibleSites() {
  const needle = $('#ws-search').value.trim().toLowerCase();
  const list = data.sites.filter(s =>
    (!needle || `${s.domain} ${s.models} ${s.note} ${s.limit}`.toLowerCase().includes(needle)) &&
    (!$('#ws-onlyBig').checked || s.volume === 'unlimited' || s.volume === 'high' || s.status === 'ok') &&
    (!$('#ws-noQueue').checked || s.queue === '-' || s.status === 'ok') &&
    (!$('#ws-onlyRef').checked || s.ref === 'y') &&
    (!$('#ws-noBad').checked || s.status !== 'bad'));
  return list.sort((a, b) => (b.status === 'ok') - (a.status === 'ok') || RANK[a.volume] - RANK[b.volume] ||
    (b.ref === 'y') - (a.ref === 'y') || SEEN[a.checked] - SEEN[b.checked] || a.domain.localeCompare(b.domain));
}

const optionText = s => [s.status === 'ok' ? '✅' : s.status === 'bad' ? '❌' : '', s.domain, VOLUME[s.volume],
  s.ref === 'y' ? 'reference upload' : '', AUTO[s.domain] ? '⚡ Start se' : ''].filter(Boolean).join(' · ');

function setFrame(url) {
  if (frame.dataset.url === url) return;
  frame.dataset.url = url;
  frame.src = url;
}

function showSite(next) {
  domain = next || null;
  if (domain) {
    $('#ws-site').value = domain;
    stored('site', domain);
  }
  const s = site();
  const auto = Boolean(s && AUTO[s.domain]);
  frame.hidden = !s || auto;
  $('#ws-auto').hidden = !auto;
  $('#ws-fallback').hidden = !s || auto;
  $('#ws-ok').disabled = $('#ws-bad').disabled = !s;
  $('#ws-ok').classList.toggle('primary', s?.status === 'ok');
  $('#ws-bad').classList.toggle('primary', s?.status === 'bad');
  setFrame(!s || auto ? 'about:blank' : EMBED[s.domain] || s.url);
  if (!s) {
    $('#ws-info').textContent = 'Filter se koi site match nahi hui.';
    return;
  }
  $('#ws-external').href = s.url;
  $('#ws-info').textContent = [s.queue === 'yes' ? '⚠ queue hai' : s.queue === 'maybe' ? '⚠ queue ho sakti hai' : '',
    CHECKED[s.checked], s.limit, s.note].filter(Boolean).join(' · ');
}

function showList() {
  const list = visibleSites();
  $('#ws-site').replaceChildren(...list.map(s => el('option', { value: s.domain, textContent: optionText(s) })));
  $('#ws-count').textContent = `${list.length} / ${data.sites.length} sites`;
  showSite(list.some(s => s.domain === domain) ? domain : (list.find(s => !AUTO[s.domain]) || list[0])?.domain);
}

function step(delta) {
  const list = visibleSites();
  if (!list.length) return;
  say('');
  const at = list.findIndex(s => s.domain === domain);
  showSite(list[at < 0 ? 0 : (at + delta + list.length) % list.length].domain);
}

async function mark(verdict) {
  const s = site();
  if (!s) return;
  const status = s.status === verdict ? '' : verdict;
  const position = visibleSites().findIndex(x => x.domain === s.domain);
  const response = await post('site-status?' + new URLSearchParams({ site: s.domain, status }));
  if (!response.ok) return say('Mark save nahi hua.');
  s.status = status;
  const list = visibleSites();
  if (!list.some(x => x.domain === s.domain)) {  // it left the list: move on to the one that took its place
    domain = list[Math.min(position, list.length - 1)]?.domain || null;
    say(`${s.domain} hata di.` + (domain ? ` Ab ${domain}.` : ''));
  }
  showList();
}

/* ---------- start-up ---------- */
async function load() {
  data = await (await fetch('api/sites')).json();
  const big = data.sites.filter(s => (s.volume === 'unlimited' || s.volume === 'high') && s.queue === '-');
  const read = big.filter(s => s.checked === 'opened' || s.checked === 'tested');
  $('#ws-summary').textContent = `${data.sites.length} no-login sites · ${big.length} "unlimited/high, koi queue nahi likhi" ` +
    `wali (${read.length} ka page padha hua). * = site ka apna dawa, image banakar test nahi hua.`;
  $('#ws-scenes').replaceChildren(...data.scenes.map((s, i) => {
    const button = el('button', { textContent: short(s.id), title: s.id });
    button.addEventListener('click', () => selectScene(i));
    return button;
  }));
  const remembered = data.scenes.findIndex(s => s.id === stored('scene'));
  current = remembered >= 0 ? remembered : Math.max(0, data.scenes.findIndex(s => !s.image));
  $('#ws-useRef').checked = stored('ref') === '1';
  domain = data.sites.some(s => s.domain === stored('site')) ? stored('site') : null;
  showScene();
  showList();
}

function open() {  // sites are only loaded once the tab is opened
  loading ||= load().catch(error => { loading = null; say('Load nahi hua: ' + error.message); });
}

$('#ws-prevScene').addEventListener('click', () => selectScene(current - 1));
$('#ws-nextScene').addEventListener('click', () => selectScene(current + 1));
$('#ws-useRef').addEventListener('change', () => { stored('ref', $('#ws-useRef').checked ? '1' : '0'); showScene(); });
$('#ws-copy').addEventListener('click', copyPrompt);
$('#ws-copy2').addEventListener('click', copyPrompt);
$('#ws-copyNegative').addEventListener('click', () => copy(data.negative, 'Negative prompt copy ho gaya.'));
$('#ws-pick').addEventListener('click', () => $('#ws-file').click());
$('#ws-file').addEventListener('change', () => { upload($('#ws-file').files[0]); $('#ws-file').value = ''; });
$('#ws-site').addEventListener('change', () => { say(''); showSite($('#ws-site').value); });
$('#ws-prev').addEventListener('click', () => step(-1));
$('#ws-next').addEventListener('click', () => step(1));
$('#ws-ok').addEventListener('click', () => mark('ok'));
$('#ws-bad').addEventListener('click', () => mark('bad'));
$('#ws-openAuto').addEventListener('click', () => window.openAuto(AUTO[domain]));
for (const id of FILTERS) $('#' + id).addEventListener('input', () => data && showList());

const imageIn = files => [...(files || [])].find(f => f.type.startsWith('image/'));
document.addEventListener('paste', event => {
  const file = !view.hidden && imageIn(event.clipboardData?.files);
  if (file) { event.preventDefault(); upload(file); }
});
document.addEventListener('dragover', event => {
  if (view.hidden) return;
  event.preventDefault();
  document.body.classList.add('over');
});
document.addEventListener('dragleave', event => { if (!event.relatedTarget) document.body.classList.remove('over'); });
document.addEventListener('drop', event => {
  document.body.classList.remove('over');
  if (view.hidden) return;
  event.preventDefault();
  const file = imageIn(event.dataTransfer?.files);
  if (file) upload(file); else say('Image file chhodo: pehle download karo, phir yahan drag karo.');
});

window.addEventListener('manha-tab', event => { if (event.detail === 'sites') open(); });
if (!view.hidden) open();
