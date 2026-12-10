# Replaces the straight 800 m city street grid by meandering streets (visual road ribbons, physics surface, props, collisions).
import re
p6='/home/claude/app/www/js/s06.js'; p7='/home/claude/app/www/js/s07.js'
s=open(p6,encoding='utf-8').read(); t=open(p7,encoding='utf-8').read()
def rep(txt,o,n,cnt=1):
    assert txt.count(o)==cnt,(o[:90],txt.count(o)); return txt.replace(o,n)
HELP='''    /* ===== curved city streets: street k / m is a meander that is straight again at the city edge (where the highways attach) and through the underpass ===== */
    const CITY_NS = [{ A: 58, L: 640, P: .7 }, { A: 50, L: 760, P: 0 }, { A: 58, L: 700, P: 4 }], CITY_EW = [{ A: 52, L: 700, P: 1.3 }, { A: 50, L: 620, P: 0 }, { A: 56, L: 740, P: 5.1 }];
    const cSm = (a, b, x) => { const q = Math.max(0, Math.min(1, (x - a) / (b - a))); return q * q * (3 - 2 * q) }, cTap = u => 1 - cSm(640, 820, Math.abs(u));
    function cfx(k, z) { const c = CITY_NS[k + 1]; let a = c.A * cTap(z); if (k == 0) a *= 1 - cSm(-700, -640, z) * (1 - cSm(-260, -200, z)); return 800 * k + a * Math.sin(6.2832 * z / c.L + c.P) }
    function cfz(m, x) { const c = CITY_EW[m + 1]; return 800 * m + c.A * cTap(x) * Math.sin(6.2832 * x / c.L + c.P) }
    function cdx(x, z) { let b = 1e9; for (let k = -1; k <= 1; k++) { const d = (cfx(k, z + 1) - cfx(k, z - 1)) / 2, v = Math.abs(x - cfx(k, z)) / Math.sqrt(1 + d * d); if (v < b) b = v } return b }
    function cdz(x, z) { let b = 1e9; for (let m = -1; m <= 1; m++) { const d = (cfz(m, x + 1) - cfz(m, x - 1)) / 2, v = Math.abs(z - cfz(m, x)) / Math.sqrt(1 + d * d); if (v < b) b = v } return b }
    const cityRoads = new THREE.Group(); world.add(cityRoads); cityRoads.visible = false;
    (function () {
      const mk = (pf, mat) => {
        const pos = [], uv = [], idx = []; let s_ = 0, prev = null;
        for (let t_ = -830; t_ <= 830.01; t_ += 6) { const c = pf(t_), c2 = pf(t_ + 1), tx = c2[0] - c[0], tz = c2[1] - c[1], l = Math.hypot(tx, tz) || 1, nx = tz / l, nz = -tx / l; if (prev) s_ += Math.hypot(c[0] - prev[0], c[1] - prev[1]); prev = c;
          pos.push(c[0] - nx * 11, 0, c[1] - nz * 11, c[0] + nx * 11, 0, c[1] + nz * 11); uv.push(0, s_ / 6000, 1, s_ / 6000) }
        for (let i = 0; i + 1 < pos.length / 6; i++) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3) }
        const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute("normal", new THREE.Float32BufferAttribute(pos.map((v, i) => i % 3 == 1 ? 1 : 0), 3)); g.setIndex(idx);
        const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.receiveShadow = true; cityRoads.add(m)
      };
      for (let k = -1; k <= 1; k++) mk(z => [cfx(k, z), z], rmA);
      for (let m = -1; m <= 1; m++) mk(x => [x, cfz(m, x)], rmB)
    })();
'''
s=rep(s,'    const rd = x => Math.abs(((x + 400) % 800 + 800) % 800 - 400);', HELP+'    const rd = x => Math.abs(((x + 400) % 800 + 800) % 800 - 400);')
# furniture (posts + lamps) along the curves, array-based collisions
FURN='''    let CITYF = [];
    function cityFurn() {
      const x0 = Math.round(P.x / 20) * 20, z0 = Math.round(P.z / 20) * 20, key = x0 + "," + z0; if (key == opk) return; opk = key; CITYF.length = 0; let n = 0, q = 0; const cap = Math.min(op.instanceMatrix.count, lp.instanceMatrix.count);
      const put = (M, i, x, z, th) => { dm.position.set(x, 0, z); dm.scale.setScalar(1); dm.rotation.set(0, th, 0); dm.updateMatrix(); M.setMatrixAt(i, dm.matrix) }, x6 = Math.round(P.x / 60) * 60, z6 = Math.round(P.z / 60) * 60;
      let kn = 0, mn = 0, bd = 1e9; for (let k = -1; k <= 1; k++) { const d = Math.abs(P.x - cfx(k, P.z)); if (d < bd) { bd = d; kn = k } } bd = 1e9; for (let m = -1; m <= 1; m++) { const d = Math.abs(P.z - cfz(m, P.x)); if (d < bd) { bd = d; mn = m } }
      const ns = (z, s, off) => { const d = (cfx(kn, z + 1) - cfx(kn, z - 1)) / 2, l = Math.sqrt(1 + d * d), nx = 1 / l, nz = -d / l; return [cfx(kn, z) + s * off * nx, z + s * off * nz, nx, nz] };
      const ew = (x, s, off) => { const d = (cfz(mn, x + 1) - cfz(mn, x - 1)) / 2, l = Math.sqrt(1 + d * d), nx = -d / l, nz = 1 / l; return [x + s * off * nx, cfz(mn, x) + s * off * nz, nx, nz] };
      const post = (px, pz) => { if (n < cap && !BRK.has(bk("o", px, pz))) { put(op, n++, px, pz, 0); CITYF.push({ t: "o", x: px, z: pz, th: 0 }) } };
      const lamp = (px, pz, nx, nz, s) => { if (q < cap && !BRK.has(bk("l", px, pz))) { const th = Math.atan2(s * nz, -s * nx); put(lp, q++, px, pz, th); CITYF.push({ t: "l", x: px, z: pz, th }) } };
      for (let s = -1; s <= 1; s += 2) {
        for (let i = -30; i <= 30; i++) {
          const z = z0 + i * 20; if (Math.abs(z) < 825) { const [px, pz] = ns(z, s, 11.9); if (cdz(px, pz) > 15) post(px, pz) }
          const x = x0 + i * 20; if (Math.abs(x) < 825) { const [px, pz] = ew(x, s, 11.9); if (cdx(px, pz) > 15) post(px, pz) }
        }
        for (let i = -8; i <= 8; i++) {
          const z = z6 + i * 60; if (Math.abs(z) < 825) { const [px, pz, nx, nz] = ns(z, s, 13.5); if (cdz(px, pz) > 15) lamp(px, pz, nx, nz, s) }
          const x = x6 + i * 60; if (Math.abs(x) < 825) { const [px, pz, nx, nz] = ew(x, s, 13.5); if (cdx(px, pz) > 15) lamp(px, pz, nx, nz, s) }
        }
      }
      op.count = n; lp.count = q; op.instanceMatrix.needsUpdate = lp.instanceMatrix.needsUpdate = true
    }
    function cityHits() { for (const f of CITYF) if (Math.abs(P.x - f.x) < 6 && Math.abs(P.z - f.z) < 6) hitBrk(f.t, f.x, f.z, .2, f.th) }
'''
s=rep(s,'    function opPosts() {', FURN+'    function opPosts() {')
s=rep(s,'if (mode == "open") opPosts()','if (mode == "open") cityFurn()')
s=rep(s,'      if (mode == "open" && Math.max(Math.abs(P.x), Math.abs(P.z)) < 830) {','      if (mode == "open") cityHits();\n      if (false) {')
s=rep(s,'roads.forEach(r => r.visible = m == "open"); op.visible','roads.forEach(r => r.visible = false); cityRoads.visible = m == "open"; op.visible')
s=rep(s,'else if (mode == "open") ok = rd(x) > (t ? 32 : 14) && rd(z) > (t ? 32 : 14) && !(rd(x) < 40 && rd(z) < 40);','else if (mode == "open") ok = cdx(x, z) > (t ? 32 : 14) && cdz(x, z) > (t ? 32 : 14) && !(cdx(x, z) < 40 && cdz(x, z) < 40);')
s=rep(s,'rd(P.x) > 14 && rd(P.z) > 14 && !inFil(P.x, P.z)','cdx(P.x, P.z) > 13.5 && cdz(P.x, P.z) > 13.5')
t=rep(t,'rd(P.x) > 14 && rd(P.z) > 14 && !inFil(P.x, P.z)','cdx(P.x, P.z) > 13.5 && cdz(P.x, P.z) > 13.5')
t=rep(t,'if (rd(x) > rmin && rd(z) > rmin && !(rd(x) < 40 && rd(z) < 40) && (!t || dc < 800)) {','if (cdx(x, z) > rmin && cdz(x, z) > rmin && !(cdx(x, z) < 40 && cdz(x, z) < 40) && (!t || dc < 800)) {')
t=rep(t,'(rd(x) < 26 || rd(z) < 26)) continue;','(cdx(x, z) < 26 || cdz(x, z) < 26)) continue;')
open(p6,'w',encoding='utf-8').write(s); open(p7,'w',encoding='utf-8').write(t); print('city curves patch applied')
