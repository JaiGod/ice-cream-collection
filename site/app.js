import * as THREE from 'three';
import { OrbitControls } from '../vendor/addons/OrbitControls.js';
import { GLTFLoader } from '../vendor/addons/GLTFLoader.js';
import { RoomEnvironment } from '../vendor/addons/RoomEnvironment.js';

const KINDS = [
  ['Cones', /cone|swirl-quartet|purple-sprinkle-swirl/],
  ['Sundaes', /sundae|coupe|parfait|split/],
  ['Bars and sandwiches', /bar$|sandwich/],
  ['Cups and gelato', /cup|tub|gelato|counter/],
  ['Bowls', /bowl|dish|medley|duo|shell/],
];
const TINTS = { 'Cones': '#f6e3cf', 'Sundaes': '#f5dde0', 'Bars and sandwiches': '#ecdccb', 'Cups and gelato': '#e3ecd9', 'Bowls': '#f3e8cf', 'Platters': '#e7e2ee' };
const kindOf = (slug) => (KINDS.find(([, re]) => re.test(slug)) || ['Platters'])[0];
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = (id) => document.getElementById(id);

/* One small viewer class drives both the hero stage and the dialog. */
class Viewer {
  constructor(canvas, { zoom = true } = {}) {
    this.canvas = canvas;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.renderer.toneMapping = THREE.NeutralToneMapping;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.scene = new THREE.Scene();
    const pmrem = new THREE.PMREMGenerator(this.renderer);
    this.scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    this.scene.environmentIntensity = 0.75;
    this.camera = new THREE.PerspectiveCamera(32, 1, 0.005, 20);
    this.sun = new THREE.DirectionalLight(0xfff1dd, 2.1);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(1024, 1024);
    this.sun.shadow.bias = -0.0004;
    this.scene.add(this.sun, this.sun.target);
    this.floor = new THREE.Mesh(new THREE.CircleGeometry(1, 48), new THREE.ShadowMaterial({ opacity: 0.2 }));
    this.floor.rotation.x = -Math.PI / 2;
    this.floor.receiveShadow = true;
    this.scene.add(this.floor);
    this.controls = new OrbitControls(this.camera, canvas);
    this.controls.enableDamping = true;
    this.controls.enablePan = false;
    this.controls.enableZoom = zoom;
    this.controls.autoRotate = !reduceMotion;
    this.controls.autoRotateSpeed = 1.6;
    this.controls.maxPolarAngle = Math.PI * 0.52;
    this.loader = new GLTFLoader();
    this.model = null;
    this.running = false;
    this.token = 0;
    new ResizeObserver(() => this.resize()).observe(canvas);
    this.resize();
  }
  resize() {
    const w = this.canvas.clientWidth, h = this.canvas.clientHeight;
    if (!w || !h) return;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    if (!this.running) this.renderer.render(this.scene, this.camera);
  }
  clear() {
    if (!this.model) return;
    this.scene.remove(this.model);
    this.model.traverse((o) => {
      if (!o.isMesh) return;
      o.geometry.dispose();
      for (const m of [].concat(o.material)) { m.map?.dispose(); m.dispose(); }
    });
    this.model = null;
  }
  async load(slug) {
    const token = ++this.token;
    const gltf = await this.loader.loadAsync(`models/${slug}.glb`);
    if (token !== this.token) return false;
    this.clear();
    this.model = gltf.scene;
    this.model.traverse((o) => {
      if (!o.isMesh) return;
      o.castShadow = !o.material.transparent;
      o.receiveShadow = true;
    });
    const box = new THREE.Box3().setFromObject(this.model);
    const size = box.getSize(new THREE.Vector3());
    const centre = box.getCenter(new THREE.Vector3());
    const r = size.length() / 2;
    this.model.position.set(-centre.x, -box.min.y, -centre.z);
    this.scene.add(this.model);
    this.floor.scale.setScalar(r * 2.4);
    const target = new THREE.Vector3(0, size.y / 2, 0);
    const dist = r / Math.sin(THREE.MathUtils.degToRad(this.camera.fov / 2)) * 1.08;
    this.camera.position.copy(target).add(new THREE.Vector3(0.62, 0.42, 1).normalize().multiplyScalar(dist));
    this.controls.target.copy(target);
    this.controls.minDistance = dist * 0.35;
    this.controls.maxDistance = dist * 1.8;
    this.sun.position.set(r * 1.6, r * 3.2, r * 2.2);
    this.sun.target.position.copy(target);
    const cam = this.sun.shadow.camera;
    cam.left = cam.bottom = -r * 1.5; cam.right = cam.top = r * 1.5;
    cam.near = r * 0.2; cam.far = r * 9;
    cam.updateProjectionMatrix();
    this.controls.update();
    if (!this.running) this.renderer.render(this.scene, this.camera);
    return true;
  }
  start() {
    if (this.running) return;
    this.running = true;
    const tick = () => {
      if (!this.running) return;
      this.controls.update();
      this.renderer.render(this.scene, this.camera);
      requestAnimationFrame(tick);
    };
    tick();
  }
  stop() { this.running = false; }
}

const fmt = new Intl.NumberFormat('en-US');
const cm = (v) => `${v.toFixed(v < 10 ? 1 : 0)} cm`;

async function main() {
  const manifest = await (await fetch('manifest.json')).json();
  const items = Object.values(manifest).sort((a, b) => a.order - b.order).map((m) => ({ ...m, kind: kindOf(m.slug) }));

  /* headline numbers come from the manifest, not from copy */
  const tris = items.reduce((n, m) => n + m.tris, 0);
  const stats = [['Models', items.length], ['Triangles', `${(tris / 1e6).toFixed(1)}M`], ['Types', new Set(items.map((m) => m.kind)).size]];
  $('stats').innerHTML = stats.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');

  /* menu grid */
  const grid = $('grid');
  for (const m of items) {
    const li = document.createElement('li');
    li.className = 'card';
    li.dataset.slug = m.slug;
    li.innerHTML = `<button type="button" aria-label="Open ${m.title} in 3D">
      <div class="tile" style="--tint:${TINTS[m.kind]}"><img src="thumbs-web/${m.slug}.webp" alt="" loading="lazy" width="400" height="400"></div>
      <div class="meta"><h3>${m.title}</h3><p class="dim">${m.kind} &middot; ${cm(m.size_cm[2])} tall</p></div></button>`;
    li.firstElementChild.addEventListener('click', () => open(m.slug));
    grid.append(li);
  }

  /* filters */
  let activeKind = 'All', query = '';
  const kinds = ['All', ...new Set(items.map((m) => m.kind))];
  const chips = $('chips');
  for (const k of kinds) {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'chip';
    b.setAttribute('aria-pressed', String(k === 'All'));
    b.innerHTML = `${k}<span>${k === 'All' ? items.length : items.filter((m) => m.kind === k).length}</span>`;
    b.addEventListener('click', () => {
      activeKind = k;
      for (const c of chips.children) c.setAttribute('aria-pressed', String(c === b));
      applyFilter();
    });
    chips.append(b);
  }
  $('q').addEventListener('input', (e) => { query = e.target.value.trim().toLowerCase(); applyFilter(); });
  let visible = items;
  function applyFilter() {
    visible = items.filter((m) => (activeKind === 'All' || m.kind === activeKind) && (!query || `${m.title} ${m.desc}`.toLowerCase().includes(query)));
    const show = new Set(visible.map((m) => m.slug));
    for (const li of grid.children) li.hidden = !show.has(li.dataset.slug);
    $('empty').hidden = visible.length > 0;
  }

  /* hero stage: a featured model that changes on each visit */
  const featured = ['sprinkle-swirl-quartet', 'banana-split', 'cherry-cone-trio', 'cookie-ice-cream-sandwiches', 'rainbow-swirl-cone', 'raspberry-ripple-bowl'];
  const heroItem = items.find((m) => m.slug === featured[Math.floor(Math.random() * featured.length)]) || items[0];
  const hero = new Viewer($('hero-canvas'), { zoom: false });
  hero.load(heroItem.slug).then(() => { $('hero-caption').textContent = heroItem.title; });
  new IntersectionObserver(([e]) => (e.isIntersecting && !dialog.open ? hero.start() : hero.stop())).observe($('hero-canvas'));
  $('hero-canvas').addEventListener('dblclick', () => open(heroItem.slug));

  /* dialog viewer */
  const dialog = $('viewer');
  let viewer = null, current = null;
  async function open(slug) {
    const m = items.find((x) => x.slug === slug);
    if (!m) return;
    current = m;
    if (!dialog.open) { dialog.showModal(); hero.stop(); }
    viewer ??= new Viewer($('viewer-canvas'));
    viewer.start();
    $('v-kind').textContent = m.kind;
    $('v-title').textContent = m.title;
    $('v-desc').textContent = m.desc;
    const [w, d, h] = m.size_cm;
    $('v-specs').innerHTML = [['Width', cm(w)], ['Depth', cm(d)], ['Height', cm(h)], ['Triangles', fmt.format(m.tris)], ['Parts', m.objects], ['Format', 'GLB, metres']]
      .map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
    $('v-download').href = `models/${m.slug}.glb`;
    $('v-download').setAttribute('download', `${m.slug}.glb`);
    history.replaceState(null, '', `#${m.slug}`);
    $('v-loading').hidden = false;
    try { await viewer.load(m.slug); } finally { if (current === m) $('v-loading').hidden = true; }
  }
  function step(dir) {
    const list = visible.includes(current) ? visible : items;
    open(list[(list.indexOf(current) + dir + list.length) % list.length].slug);
  }
  $('v-prev').addEventListener('click', () => step(-1));
  $('v-next').addEventListener('click', () => step(1));
  $('v-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', (e) => { if (e.target === dialog) dialog.close(); });
  dialog.addEventListener('close', () => {
    viewer?.stop();
    history.replaceState(null, '', location.pathname + location.search);
    if ($('hero-canvas').getBoundingClientRect().bottom > 0) hero.start();
  });
  dialog.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') step(1);
    if (e.key === 'ArrowLeft') step(-1);
  });
  $('v-spin').addEventListener('click', (e) => {
    viewer.controls.autoRotate = !viewer.controls.autoRotate;
    e.currentTarget.setAttribute('aria-pressed', String(viewer.controls.autoRotate));
    e.currentTarget.textContent = viewer.controls.autoRotate ? 'Pause turning' : 'Resume turning';
  });
  $('surprise').addEventListener('click', () => open(items[Math.floor(Math.random() * items.length)].slug));
  if (location.hash.length > 1) open(location.hash.slice(1));

  /* music: the control only appears if the track is actually in the repo */
  const audio = $('audio'), music = $('music');
  fetch(audio.src, { method: 'HEAD' }).then((r) => {
    if (!r.ok) return;
    music.hidden = false; $('music-credit').hidden = false;
    audio.volume = 0.5;
    music.addEventListener('click', async () => {
      if (audio.paused) { try { await audio.play(); } catch { return; } } else audio.pause();
      music.setAttribute('aria-pressed', String(!audio.paused));
      music.querySelector('.music-label').textContent = audio.paused ? 'Play music' : 'Pause music';
    });
  }).catch(() => {});
}
main();
