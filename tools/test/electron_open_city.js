// Open-world visual check: overview from above (secondary camera) + street-level shots. Usage: STEPS=over,0:250 electron . (WAIT ms between steps)
const { app, BrowserWindow } = require('electron'); const fs = require('fs');
app.commandLine.appendSwitch('use-gl', 'angle'); app.commandLine.appendSwitch('use-angle', 'swiftshader'); app.commandLine.appendSwitch('enable-unsafe-swiftshader'); app.commandLine.appendSwitch('ignore-gpu-blocklist'); app.commandLine.appendSwitch('no-sandbox');
const sleep = ms => new Promise(r => setTimeout(r, ms)); const L = (...a) => console.log(a.join(' '));
app.whenReady().then(async () => {
  const win = new BrowserWindow({ width: 960, height: 480, show: false, webPreferences: { contextIsolation: false, webSecurity: false } });
  const errs = []; win.webContents.on('console-message', (e, lv, m, l, s) => { if (lv >= 2) errs.push(m.slice(0, 200) + ' @' + (s || '').split('/').pop() + ':' + l) });
  const ev = c => win.webContents.executeJavaScript(c, true);
  win.loadURL('file://' + (process.env.GAME || '/home/claude/app/www/index.html'));
  let ok = false; for (let i = 0; i < 600 && !ok; i++) { await sleep(500); try { ok = await ev("typeof ready!=='undefined' && ready===true") } catch (e) { } }
  const e0 = errs.length; await ev("document.getElementById('menu').style.display='none'; menuOn=false; go('open')"); await sleep(Number(process.env.WAIT || 25000));
  for (const s of (process.env.STEPS || 'over').split(',')) {
    if (s == 'over') {
      const url = await ev("(function(){ const c2=new THREE.PerspectiveCamera(48,2,10,9000); c2.position.set(0,2250,1); c2.lookAt(0,0,0); const f=S.fog; S.fog=null; R.render(S,c2); const u=R.domElement.toDataURL('image/png'); S.fog=f; return u })()");
      fs.writeFileSync('/tmp/el/ow_over.png', Buffer.from(url.split(',')[1], 'base64')); L('shot over'); continue }
    const [x, z] = s.split(':'); await ev(`(function(){ const z=${z}, x=${x=='c'?'cfx(0,z)':x}; P.x=x; P.z=z; P.vx=0; P.vz=0; P.h=Math.atan2(cfx(0,z+1)-cfx(0,z-1),2) })()`).catch(e => L('pos err', e.message));
    await sleep(Number(process.env.WAIT || 25000)); const img = await win.webContents.capturePage(); fs.writeFileSync('/tmp/el/ow_' + s.replace(':', '_') + '.png', img.toPNG()); L('shot', s, await ev('Math.round(P.x)+","+Math.round(P.z)').catch(() => '?'))
  }
  L('new errors', errs.length - e0); errs.slice(e0).slice(0, 5).forEach(x => L('  ERR', x)); app.quit();
});
