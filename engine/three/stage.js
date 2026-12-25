// Sân khấu 3D bằng three.js (MIT), chạy WebGL trên CPU. Đơn vị là pixel của khung 1080×1920 tại mặt phẳng nhân vật (z = 0), y hướng lên.
// Tranh nền được chiếu từ máy quay gốc lên khối thật: tường đứng ở xa, nền nằm ngang. Máy đi đến đâu phối cảnh đúng đến đó.
// Python (engine/stage3d.py) gửi cảnh, từng khung nhân vật và máy quay; trang này trả lại điểm ảnh.
import * as T from 'three';

T.ColorManagement.enabled = false;
const S = await (await fetch('/scene.json')).json();
const raw = async u => new Uint8Array(await (await fetch(u)).arrayBuffer());
const { w, h, D0, ground, box: [X0, Y0, X1, Y1] } = S;
const canvas = document.createElement('canvas');
const R = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
R.outputColorSpace = T.LinearSRGBColorSpace;
R.setSize(w, h, false);
R.sortObjects = true;
const gl = R.getContext();
const fail = m => fetch('/fail', { method: 'POST', body: String(m).slice(0, 3000) });
R.debug.onShaderError = (g, p, v, f) => fail('shader: ' + g.getShaderInfoLog(v) + g.getShaderInfoLog(f));
addEventListener('error', e => fail(e.message)); addEventListener('unhandledrejection', e => fail(e.reason?.stack ?? e.reason));
const world = new T.Scene(), eye = new T.PerspectiveCamera(2 * Math.atan(960 / D0) * 180 / Math.PI, 9 / 16, 40, D0 * 14);
const col = c => new T.Color(c);
const FY = 960 - ground;                                             // độ cao mặt đất

function tex(data, tw, th, mip = false) {
  const t = new T.DataTexture(data, tw, th, T.RGBAFormat);
  t.colorSpace = T.NoColorSpace; t.magFilter = T.LinearFilter; t.minFilter = mip ? T.LinearMipmapLinearFilter : T.LinearFilter;
  t.generateMipmaps = mip; t.wrapS = mip ? T.ClampToEdgeWrapping : T.MirroredRepeatWrapping; t.needsUpdate = true;
  return t;
}
const [cw, ch] = S.char;
const cast = tex(new Uint8Array(cw * ch * 4), cw, ch, true);
const U = {                                                          // dùng chung cho mọi vật liệu
  D0: { value: D0 }, area: { value: new T.Vector4(X0, Y0, X1 - X0, Y1 - Y0) }, blur: { value: 0 }, time: { value: 0 },
  actor: { value: cast }, win: { value: new T.Vector4(0, 0, 1080, 1920) }, eyeAt: { value: new T.Vector3() },
  L: { value: new T.Vector3(...S.light.dir) }, dark: { value: col(S.light.shadow) }, darkA: { value: S.light.shadow_a }, wet: { value: S.wet }, FY: { value: FY },
};
const VERT = 'varying vec3 P; void main(){ vec4 q = modelMatrix * vec4(position, 1.); P = q.xyz; gl_Position = projectionMatrix * viewMatrix * q; }';
const LIB = `
varying vec3 P;
uniform float D0, blur, time, darkA, wet, FY; uniform vec4 area, win; uniform vec3 eyeAt, L, dark; uniform sampler2D actor;
vec2 pix(vec3 p){ float k = D0 / (D0 - p.z); return vec2(540. + p.x * k, 960. - p.y * k); }          // điểm 3D rơi vào đâu trên tranh gốc
vec2 spot(vec3 p){ return (pix(p) - area.xy) / area.zw; }
float inside(vec2 q){ vec2 e = smoothstep(vec2(0.), vec2(.01), q) * smoothstep(vec2(0.), vec2(.01), 1. - q); return e.x * e.y; }
vec4 body(vec3 p, float lod){ vec2 q = (vec2(540. + p.x, 960. - p.y) - win.xy) / win.zw; return textureLod(actor, q, lod) * inside(q); }
float shade(vec3 p){                                                                              // lần tia về phía đèn, chạm nhân vật thì tối
  float t = -p.z / L.z; if (t <= 0.) return 0.;
  vec3 q = p + L * t; float s = win.w / 2304.;
  return body(q, clamp(log2(1. + t * .018 / s), 0., 5.)).a * exp(-t / 2600.);
}`;
const PIC = `
uniform sampler2D t0, t1, t2;
vec4 pick(vec2 q, float b){ return b <= .4 ? mix(texture2D(t0, q), texture2D(t1, q), b / .4) : mix(texture2D(t1, q), texture2D(t2, q), (b - .4) / .6); }`;

function material(frag, uniforms, extra = {}) {
  return new T.ShaderMaterial({
    vertexShader: VERT, fragmentShader: LIB + frag, uniforms: { ...U, ...uniforms }, transparent: true, depthWrite: false,
    blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, side: T.DoubleSide, ...extra,
  });
}

// ── tranh nền trên khối thật ──
const lives = [];
async function layer(q, n) {
  const pics = [];
  for (let k = 0; k < 3; k++) {
    const f = q.levels[Math.min(k, q.levels.length - 1)];
    pics.push(k < q.levels.length ? tex(await raw(`/tex/${q.i}/${k}`), f[0], f[1]) : pics[k - 1]);
  }
  const u = { t0: { value: pics[0] }, t1: { value: pics[1] }, t2: { value: pics[2] }, top: { value: S.top } };
  const stand = (D, frag, order) => {
    const s = D / D0, m = new T.Mesh(new T.PlaneGeometry((X1 - X0) * 3 * s, (Y1 - Y0) * s * 1.4), material(frag, u));
    m.position.set(((X0 + X1) / 2 - 540) * s, 0, D0 - D); m.renderOrder = order; world.add(m); return m;
  };
  if (q.kind === 'nền') {
    stand(q.D * .998, PIC + 'uniform float top; void main(){ if (pix(P).y > top) discard; vec4 c = pick(spot(P), blur); float s = shade(P) * darkA * .8; gl_FragColor = vec4(mix(c.rgb, dark * c.a, s), c.a); }', n);
    const far = D0 - q.D, near = D0 * .62, m = new T.Mesh(new T.PlaneGeometry((X1 - X0) * 4, near - far), material(PIC + `
      uniform float top; uniform sampler2D wall; uniform float wallZ;
      float ripple(vec2 q){ return sin(q.x * .021 + time * .7) * sin(q.y * .034 - time * .9) + .5 * sin(q.x * .057 + q.y * .043 + time * 1.3); }
      void main(){
        vec4 c = pick(spot(P), blur);
        vec3 V = normalize(P - eyeAt);
        if (wet > 0.) {                                                                            // đường ướt: tia phản xạ gặp người trước, gặp phố sau
          vec3 r = vec3(V.x, -V.y, V.z); float n = ripple(P.xz);
          vec3 a = P + r * ((wallZ - P.z) / r.z); a.x += n * 26.; vec3 m = texture2D(wall, spot(a)).rgb;
          if (P.z > 0.) { vec3 b = P + r * (-P.z / r.z); b.x += n * 5.; vec4 k = body(b, 1.6 + P.z * .004); m = m * (1. - k.a) + k.rgb; }
          float f = wet * mix(.22, .85, pow(1. - abs(V.y), 4.));
          c.rgb = mix(c.rgb, c.rgb * .55 + m * .75, f);
        }
        float s = shade(P) * darkA;
        float foot = body(vec3(P.x, FY + 16., 0.), 4.).a * exp(-abs(P.z + 6.) / 34.);
        c.rgb = mix(c.rgb, dark, clamp(max(s, foot * .75), 0., .8));
        gl_FragColor = vec4(c.rgb, 1.);
      }`, { ...u, wall: { value: wallTex }, wallZ: { value: wallZ } }));
    m.rotation.x = -Math.PI / 2; m.position.set(210, FY, (near + far) / 2); m.renderOrder = n + .5; world.add(m);
  } else if (q.kind === 'trước') {
    u.gone = { value: 1 };
    const m = stand(q.D, PIC + 'uniform float gone; void main(){ gl_FragColor = pick(spot(P), 0.) * gone; }', 60 + n);
    m.userData.near = u.gone;
  } else {
    stand(q.D, PIC + `void main(){ vec4 c = pick(spot(P), blur); ${q.kind === 'tường' ? 'float s = shade(P) * darkA * .8; c.rgb = mix(c.rgb, dark * c.a, s);' : ''} gl_FragColor = c; }`, n);
    if (q.kind === 'tường') { wallTex = pics[2]; wallZ = D0 - q.D; }
  }
}
let wallTex = tex(new Uint8Array([40, 36, 60, 255]), 1, 1), wallZ = -D0;
for (const [n, q] of S.layers.entries()) {
  if (q.levels.length) await layer(q, n);
  if (q.live) {                                                      // phần động vẽ lại từng khung
    const t = tex(new Uint8Array(q.live[0] * q.live[1] * 4), ...q.live), s = q.D / D0 * .997;
    const m = new T.Mesh(new T.PlaneGeometry((X1 - X0) * s, (Y1 - Y0) * s), material('uniform sampler2D t0; void main(){ gl_FragColor = texture2D(t0, spot(P)); }', { t0: { value: t } }, { depthTest: q.kind !== 'nền' }));
    m.position.set(((X0 + X1) / 2 - 540) * s, 0, D0 - D0 * s); m.renderOrder = q.kind === 'trước' ? 60 + n : n + .7; world.add(m); lives.push(t);
  }
}

// ── nhân vật ──
const actors = new T.Mesh(new T.PlaneGeometry(1, 1), material('void main(){ vec4 c = body(P, 0.); if (c.a < .004) discard; gl_FragColor = c; }', {}));
actors.renderOrder = 40; world.add(actors);

// ── vật thể 3D thật, viền mực giống nét vẽ ──
function toon(frag, uniforms = {}) {
  return new T.ShaderMaterial({
    uniforms: { ...U, ...uniforms }, vertexShader: 'varying vec3 N, V, O; varying vec3 C; void main(){ mat4 M = modelMatrix; vec3 c = vec3(1.);\n#ifdef USE_INSTANCING\nM = modelMatrix * instanceMatrix;\n#endif\n#ifdef USE_INSTANCING_COLOR\nc = instanceColor;\n#endif\nvec4 q = M * vec4(position, 1.); C = c; O = position; N = normalize(mat3(M) * normal); V = normalize(cameraPosition - q.xyz); gl_Position = projectionMatrix * viewMatrix * q; }',
    fragmentShader: 'varying vec3 N, V, O, C; uniform vec3 L; uniform float time; ' + frag,
  });
}
const ink = px => new T.ShaderMaterial({
  side: T.BackSide, uniforms: { px: { value: px } },
  vertexShader: 'uniform float px; void main(){ mat4 M = modelMatrix;\n#ifdef USE_INSTANCING\nM = modelMatrix * instanceMatrix;\n#endif\nvec4 q = viewMatrix * M * vec4(position, 1.); vec3 n = normalize(mat3(viewMatrix) * mat3(M) * normal); q.xyz += n * px * (-q.z / ' + D0.toFixed(1) + '); gl_Position = projectionMatrix * q; }',
  fragmentShader: 'void main(){ gl_FragColor = vec4(.165, .13, .21, 1.); }',
});
let seed = 7;
const rnd = (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * (seed / 2147483647); };
const tick = [];

function halos(list) {                                               // quầng sáng cộng màu quanh đèn: [x, y, z, r, màu]
  const g = new T.BufferGeometry(), p = [], c = [], s = [];
  for (const [x, y, z, r, k] of list) { p.push(x, y, z); s.push(r); const q = col(k); c.push(q.r, q.g, q.b); }
  g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('tone', new T.Float32BufferAttribute(c, 3)); g.setAttribute('size', new T.Float32BufferAttribute(s, 1));
  const m = new T.Points(g, new T.ShaderMaterial({
    uniforms: U, transparent: true, depthWrite: false, blending: T.AdditiveBlending,
    vertexShader: `attribute vec3 tone; attribute float size; varying vec3 C; uniform float time; void main(){ C = tone * (.92 + .08 * sin(time * 2.3 + position.x)); vec4 q = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * q; gl_PointSize = min(1000., size * 2. * ${(D0 * h / 1920).toFixed(1)} / -q.z); }`,
    fragmentShader: 'varying vec3 C; void main(){ float d = length(gl_PointCoord - .5) * 2.; float a = pow(max(0., 1. - d), 2.2); gl_FragColor = vec4(C * a, 1.) ; }',
  }));
  m.renderOrder = 30; m.frustumCulled = false; world.add(m); return g;
}

function motes(n, colors, { up = 14, size = [3, 9], a = .5, z = [-900, 1300] } = {}) {      // bụi sáng trôi trong không khí, gần ống kính thì nhòe to
  const g = new T.BufferGeometry(), p = [], c = [], s = [];
  for (let i = 0; i < n; i++) { p.push(rnd(-1100, 1100), rnd(-900, 1000), rnd(...z)); const q = col(colors[i % colors.length]); c.push(q.r, q.g, q.b); s.push(rnd(...size), rnd(0, 6.28)); }
  g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('tone', new T.Float32BufferAttribute(c, 3)); g.setAttribute('size', new T.Float32BufferAttribute(s, 2));
  const m = new T.Points(g, new T.ShaderMaterial({
    uniforms: U, transparent: true, depthWrite: false, blending: T.AdditiveBlending,
    vertexShader: `attribute vec3 tone; attribute vec2 size; varying vec4 C; uniform float time, D0; void main(){
      vec3 p = position; p.y = mod(p.y + 900. + time * ${up.toFixed(1)} * (.6 + size.x * .08), 1900.) - 900.; p.x += sin(time * .5 + size.y) * 34.; p.z += cos(time * .37 + size.y) * 30.;
      vec4 q = modelViewMatrix * vec4(p, 1.); float f = D0 / max(60., -q.z), o = abs(f - D0 / length(cameraPosition)) * 7.;
      gl_PointSize = min(150., (size.x * f + o * 2.4) * 2. * ${(h / 1920).toFixed(3)}); C = vec4(tone, ${a.toFixed(2)} * (.55 + .45 * sin(time * 1.6 + size.y * 3.)) * size.x * f / (size.x * f + o * 2.4) * smoothstep(120., 420., -q.z)); gl_Position = projectionMatrix * q; }`,
    fragmentShader: 'varying vec4 C; void main(){ float d = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(C.rgb * C.a * smoothstep(1., .72, d) * (.7 + .3 * d), 1.); }',
  }));
  m.renderOrder = 50; m.frustumCulled = false; world.add(m);
}

function lanterns() {                                                // dây đèn lồng căng qua phố, mỗi chiếc là khối thật, đung đưa quanh điểm treo
  const tone = ['#f2574a', '#f7a13f', '#f27fa0', '#6fc1b0', '#f2574a', '#ffce5a', '#b38bf0'], hang = [], glow = [];
  const prof = []; for (let i = 0; i <= 14; i++) { const a = Math.PI * i / 14; prof.push(new T.Vector2(Math.max(.02, Math.sin(a) ** .8), -Math.cos(a) * .82)); }
  const shell = new T.LatheGeometry(prof, 28); shell.computeVertexNormals();
  const cap = new T.CylinderGeometry(.36, .42, .2, 18), tail = new T.CylinderGeometry(.05, .12, .8, 8);
  let n = 0;
  for (const [z, y, r, gap, off] of [[-260, 640, 62, 330, 60], [-620, 560, 58, 300, -90], [-960, 470, 56, 290, 30], [-1200, 380, 50, 270, 140]]) {
    const pts = [];
    for (let x = -1500 + off; x <= 1500; x += gap) {
      const yy = y + Math.sin(x * .0061 + z) * 34 - 46 * Math.cos(x * .0021), c = tone[(n * 3 + (z & 3)) % 7], s = r * rnd(.86, 1.2), g = new T.Group();
      n++;
      const m = new T.Mesh(shell, toon(`uniform vec3 K; void main(){ float f = max(0., dot(normalize(N), normalize(V))); float rib = smoothstep(.0, .22, abs(fract(atan(O.x, O.z) * 2.2282) - .5)); vec3 c = mix(K * .62, K, smoothstep(.05, .5, f)); c = mix(c, vec3(1., .93, .68), smoothstep(.45, 1., f) * .72); c *= mix(.86, 1., rib); gl_FragColor = vec4(c, 1.); }`, { K: { value: col(c) } }));
      const dark = toon('void main(){ float k = .5 + .5 * dot(normalize(N), normalize(V)); gl_FragColor = vec4(mix(vec3(.25, .16, .2), vec3(.86, .6, .3), k), 1.); }');
      const o = new T.Mesh(shell, ink(3.4)), a = new T.Mesh(cap, dark), b = new T.Mesh(cap, dark), d = new T.Mesh(tail, dark);
      a.position.y = .84; b.position.y = -.84; d.position.y = -1.3;
      const body = new T.Group(); body.add(o, m, a, b, d); body.scale.setScalar(s); body.position.y = -s * 1.5;
      g.add(body); g.position.set(x, yy, z); world.add(g); hang.push([g, rnd(0, 6.28), rnd(.8, 1.3)]);
      glow.push([x, yy - s * 1.5, z + 5, s * 4.2, col(c).multiplyScalar(.42)]);
      pts.push(new T.Vector3(x, yy, z), new T.Vector3(x + gap / 2, yy - 22, z));
    }
    const wire = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts), 160, 2.2, 5), new T.MeshBasicMaterial({ color: 0x2a2342 })); world.add(wire);
  }
  halos(glow);
  tick.push(t => { for (const [g, p, v] of hang) { g.rotation.z = Math.sin(t * 1.25 * v + p) * .10; g.rotation.x = Math.sin(t * .9 * v + p * 2) * .07; } });
}

function moonbeam() {                                                // ánh trăng xiên qua cửa sổ, vệt sáng rơi xuống sàn
  const z = wallZ, k = (D0 - z) / D0, x0 = (165 - 540) * k, x1 = (540 - 540) * k, y0 = (960 - 480) * k, y1 = (960 - 820) * k;
  for (let i = 0; i < 4; i++) {
    const a = i / 4, xa = x0 + (x1 - x0) * a, xb = xa + (x1 - x0) * .2, g = new T.BufferGeometry(), dx = 420, dz = 1250;
    g.setAttribute('position', new T.Float32BufferAttribute([xa, y0, z, xb, y0, z, xa + dx, FY, z + dz, xb + dx + 90, FY, z + dz], 3));
    g.setAttribute('uv', new T.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 1, 1], 2)); g.setIndex([0, 1, 2, 1, 3, 2]);
    const m = new T.Mesh(g, new T.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, vertexShader: 'varying vec2 q; void main(){ q = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: `varying vec2 q; uniform float time; void main(){ float a = smoothstep(0., .3, q.x) * smoothstep(1., .7, q.x) * smoothstep(0., .08, q.y) * pow(1. - q.y, 1.3); gl_FragColor = vec4(vec3(.50, .66, 1.) * a * ${(.17 - .02 * i).toFixed(3)} * (.9 + .1 * sin(time * .8 + ${i}.)), 1.); }` }));
    m.renderOrder = 31; world.add(m);
  }
}

function hearts(list) {                                              // tim 3D bay lên quanh hai người: [giây bắt đầu, giây kết thúc, x, số lượng]
  const s = new T.Shape(); s.moveTo(0, -1); s.bezierCurveTo(-1.35, -.1, -1.05, 1, -.45, .9); s.bezierCurveTo(-.15, .86, 0, .6, 0, .42); s.bezierCurveTo(0, .6, .15, .86, .45, .9); s.bezierCurveTo(1.05, 1, 1.35, -.1, 0, -1);
  const g = new T.ExtrudeGeometry(s, { depth: .34, bevelEnabled: true, bevelSize: .16, bevelThickness: .18, bevelSegments: 4, curveSegments: 14 }); g.translate(0, 0, -.17);
  const tone = ['#ef5d7b', '#ff8fa8', '#f7a13f', '#ef5d7b', '#ffc2cf'];
  for (const [t0, t1, x, n] of list) for (let i = 0; i < n; i++) {
    const m = new T.Mesh(g, toon('uniform vec3 K; void main(){ float l = dot(normalize(N), normalize(L + vec3(0., .5, 0.))); vec3 c = mix(K * .68, K, smoothstep(-.05, .1, l)); float s = pow(max(0., dot(reflect(-normalize(L), normalize(N)), normalize(V))), 24.); gl_FragColor = vec4(mix(c, vec3(1.), smoothstep(.25, .5, s) * .8), 1.); }', { K: { value: col(tone[i % 5]) } }));
    const o = new T.Mesh(g, ink(4)); m.add(o); world.add(m); m.frustumCulled = o.frustumCulled = false;
    const back = i % 3 > 0, side = i % 2 ? 1 : -1;                     // phía trước chỉ bay hai bên rìa, không che mặt
    const q = { x: x + (back ? rnd(-460, 460) : side * rnd(400, 500)), y: rnd(-420, -60), z: back ? rnd(-520, -90) : rnd(60, 260), s: back ? rnd(24, 48) : rnd(20, 30), v: rnd(230, 400), p: rnd(0, 6.28), r: rnd(1.2, 2.6), t: t0 + i / n * Math.max(.1, Math.min(1.6, t1 - t0 - .8)) };
    tick.push(t => {
      const u = t - q.t; m.visible = u > 0 && t < t1; if (!m.visible) return;
      const k = 1 - Math.exp(-u * 9) * Math.cos(u * 15);
      m.scale.setScalar(Math.max(.01, q.s * k * Math.min(1, (t1 - t) * 4))); m.position.set(q.x + Math.sin(u * 1.9 + q.p) * 46, q.y + q.v * u, q.z); m.rotation.set(.12 * Math.sin(u + q.p), u * q.r + q.p, .22 * Math.sin(u * 1.7 + q.p));
    });
  }
}

const SETS = { 'đèn lồng': lanterns, 'ánh trăng': moonbeam };
for (const n of S.sets) SETS[n]();
if (S.motes) motes(S.motes.n, S.motes.colors, S.motes);
if (S.hearts.length) hearts(S.hearts);

// ── vòng dựng khung ──
const px = new Uint8Array(w * h * 4);
const look = new T.Vector3();
await fetch('/ready', { method: 'POST', body: gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER) });
for (;;) {
  const b = await (await fetch('/next')).arrayBuffer();
  if (!b.byteLength) break;
  const n = new DataView(b).getUint32(0, true), f = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n)));
  let at = f.at;
  cast.image.data = new Uint8Array(b, at, cw * ch * 4); cast.needsUpdate = true; at += cw * ch * 4;
  for (const t of lives) { const k = t.image.width * t.image.height * 4; t.image.data = new Uint8Array(b, at, k); t.needsUpdate = true; at += k; }
  U.time.value = f.t; U.blur.value = f.blur; U.win.value.set(...f.win);
  actors.scale.set(f.win[2], f.win[3], 1); actors.position.set(f.win[0] + f.win[2] / 2 - 540, 960 - f.win[1] - f.win[3] / 2, 0);
  const d = D0 / f.z, [yaw, pitch] = f.orbit;
  look.set(f.x - 540, 960 - f.y, 0);
  eye.position.set(look.x + d * Math.sin(yaw) * Math.cos(pitch), Math.max(FY + 60, look.y + d * Math.sin(pitch)), d * Math.cos(yaw) * Math.cos(pitch));
  eye.up.set(-Math.sin(f.roll), Math.cos(f.roll), 0); eye.lookAt(look); eye.updateMatrixWorld();
  U.eyeAt.value.copy(eye.position);
  world.traverse(m => { if (m.userData.near) m.userData.near.value = T.MathUtils.smoothstep(eye.position.z - m.position.z, D0 * .12, D0 * .34); });
  for (const k of tick) k(f.t);
  R.render(world, eye);
  gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
  await fetch('/done', { method: 'POST', body: px });
}
