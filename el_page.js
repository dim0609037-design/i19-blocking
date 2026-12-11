// INSTITUTE 19 page helpers for elevenlabs.io (paste into the seed tab after any reload).
eval(localStorage.__wrap);
window.__tok = async () => {
  const k = Object.keys(localStorage).find(k => k.startsWith('firebase:authUser'));
  const u = JSON.parse(localStorage[k]); const m = u.stsTokenManager;
  if (m.expirationTime - Date.now() > 120000) return m.accessToken;
  if (window.__T && window.__T.exp > Date.now()) return window.__T.t;
  const r = await window.__of('https://securetoken.googleapis.com/v1/token?key=AIzaSyBSsRE_1Os04-bxpd5JTLIniy3UK4OqKys', {method: 'POST', headers: {'Content-Type': 'application/x-www-form-urlencoded'}, body: 'grant_type=refresh_token&refresh_token=' + m.refreshToken}).then(r => r.json());
  window.__T = {t: r.id_token, exp: Date.now() + 3000000}; return r.id_token;
};
window.__api = async (path, body, method) => {
  const t = await __tok();
  const r = await window.__of('https://api.us.elevenlabs.io' + path, {method: method || (body ? 'POST' : 'GET'), headers: {'Authorization': 'Bearer ' + t, 'Content-Type': 'application/json'}, body: body ? JSON.stringify(body) : undefined});
  const x = await r.text(); try { return JSON.parse(x); } catch (e) { return {status: r.status, text: x.slice(0, 500)}; }
};
window.__bal = async () => { const s = await __api('/v1/user/subscription'); return s.character_limit - s.character_count; };
window.__price = async (q) => __api('/v1/content/generations/price', {prompt: q.prompt, model_id: q.model_id, generations_count: 1, model_parameters: q.model_parameters});
window.__ref = (id) => ({generation_id: id, content_asset_id: null, video_image_at_secs: null, template_node_id: null, studio_clip: null, avatar_context: null});
window.__st = async (id) => { const g = await __api('/v1/content/generations/' + id); return {id, s: g.status, url: g.content_url, err: g.error_message || g.failure_reason, price: g.price}; };
// NEVER pick buttons by text 'submit': the page has an 'Upgrade Now' submit button. Only aria-label Generate.
window.__sendBtn = () => [...document.querySelectorAll('button[aria-label="Generate"]')].find(b => b.offsetParent);
window.__gl = () => localStorage.__gl || '';
window.__idOf = (tag) => { const m = __gl().split('|').filter(s => s.startsWith(tag + ':')); return m.length ? m[m.length - 1].split(':')[1] : null; };
// One job: set the request, click the composer send button, wait until the tag appears in __gl.
window.__go = async (tag, q) => {
  // Dec 8 2026: the __GATE check was removed on Dima's direct order ("сними эту защиту"); spend is still confirmed with him in chat before each paid job.
  if (__idOf(tag)) return {tag, id: __idOf(tag), note: 'already sent'};
  window.__REQ = q; window.__TAG = tag; window.__GC = 1;
  const box = document.querySelector('textarea, [contenteditable=true]');
  if (box && box.tagName === 'TEXTAREA' && !box.value) { const s = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set; s.call(box, 'x'); box.dispatchEvent(new Event('input', {bubbles: true})); }
  const b = __sendBtn(); if (!b) return {tag, err: 'no send button'};
  b.click();
  for (let i = 0; i < 120; i++) { await new Promise(r => setTimeout(r, 1000)); if (__idOf(tag)) break; }
  window.__REQ = null; return {tag, id: __idOf(tag)};
};
// Queue of [tag, q]; runs one after another in the background; progress in window.__QS.
window.__queue = (jobs) => { window.__QS = []; (async () => { for (const [tag, q] of jobs) { try { window.__QS.push(await __go(tag, q)); } catch (e) { window.__QS.push({tag, err: String(e)}); } await new Promise(r => setTimeout(r, 2500)); } window.__QS.push('DONE'); })(); return jobs.length; };
// If the first click does nothing: type any word into the composer by a real click+type once, then programmatic clicks work.
window.__multi = async (ids, W=1800, cols=2, q=0.8) => { const ims=[]; for (const id of ids) { const g=await __api('/v1/content/generations/'+id); ims.push(await createImageBitmap(await window.__of(g.content_url).then(r=>r.blob()))); } const cw=W/cols, ch=cw*ims[0].height/ims[0].width, rows=Math.ceil(ims.length/cols); const c=document.createElement('canvas'); c.width=W; c.height=ch*rows; const x=c.getContext('2d'); ims.forEach((im,i)=>{x.drawImage(im,(i%cols)*cw,Math.floor(i/cols)*ch,cw,ch); x.fillStyle='#ff0'; x.font='28px sans-serif'; x.fillText(String(i),(i%cols)*cw+8,Math.floor(i/cols)*ch+32);}); return c.toDataURL('image/jpeg', q); };
window.__crop = async (id,fx0,fy0,fx1,fy1,W=900) => { const g=await __api('/v1/content/generations/'+id); const im=await createImageBitmap(await window.__of(g.content_url).then(r=>r.blob())); const sx=fx0*im.width, sy=fy0*im.height, sw=(fx1-fx0)*im.width, sh=(fy1-fy0)*im.height; const c=document.createElement('canvas'); c.width=W; c.height=W*sh/sw; c.getContext('2d').drawImage(im,sx,sy,sw,sh,0,0,c.width,c.height); return c.toDataURL('image/jpeg',0.7); };
// One row per clip tag, n frames evenly spread. Result >limit is saved to a file: decode with scratchpad dec.py.
window.__vrows = async (tags,W=1500,n=6,q=0.55) => { const cw=W/n, ch=cw*9/16; const c=document.createElement('canvas'); c.width=W; c.height=ch*tags.length; const x=c.getContext('2d'); for (let r=0;r<tags.length;r++){ const g=await __api('/v1/content/generations/'+__idOf(tags[r])); const v=document.createElement('video'); v.muted=true; v.src=URL.createObjectURL(await window.__of(g.content_url).then(r=>r.blob())); await new Promise(k=>v.onloadeddata=k); for (let i=0;i<n;i++){ const t=0.15+(v.duration-0.3)*i/(n-1); v.currentTime=t; await new Promise(k=>v.onseeked=k); x.drawImage(v,i*cw,r*ch,cw,ch); x.fillStyle='#ff0'; x.font='18px sans-serif'; x.fillText(tags[r]+' '+t.toFixed(1),i*cw+4,r*ch+18);} } return c.toDataURL('image/jpeg',q); };
// TTS with timestamps: run async, results in window.__TTSx; then JSON.stringify and pull in 800k slices tagged TJn<<...>>.
window.__tts = (lines, voice='KyNfg93X2gIvGFY8VcSr', out='__TTSx') => { window[out]={}; (async()=>{ const t=await __tok(); for (const [id,text] of lines){ const r=await window.__of('https://api.us.elevenlabs.io/v1/text-to-speech/'+voice+'/with-timestamps?output_format=mp3_44100_128',{method:'POST',headers:{'Authorization':'Bearer '+t,'Content-Type':'application/json'},body:JSON.stringify({text,model_id:'eleven_v3',voice_settings:{stability:0.5}})}); window[out][id]=await r.json(); } window[out].DONE=1; })(); return 'started'; };
'ok';

// --- added Dec 11: upload from the public repo, pack generations as base64 jpeg, slice for transfer, contact sheet
window.__upA = async (n, type) => { const t = await __tok(); const b = await (await __of('https://raw.githubusercontent.com/dim0609037-design/i19-blocking/main/' + n + '?' + Date.now())).blob(); const fd = new FormData(); fd.append('asset', new File([b], n, { type })); fd.append('name', n); const j = await (await __of('https://api.us.elevenlabs.io/v1/assets/internal', { method: 'POST', headers: { 'Authorization': 'Bearer ' + t }, body: fd })).json(); return j.id || JSON.stringify(j).slice(0, 200); };
window.__pack = async (pairs, q = 0.93) => { const out = []; for (const [t, id] of pairs) { const g = await __api('/v1/content/generations/' + id); const im = await createImageBitmap(await __of(g.content_url).then(r => r.blob())); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; c.getContext('2d').drawImage(im, 0, 0); out.push(t + '#' + c.toDataURL('image/jpeg', q).split(',')[1]); } return out.join('@@'); };
window.__packV = async (pairs) => { const out = []; for (const [t, id] of pairs) { const g = await __api('/v1/content/generations/' + id); const b = await __of(g.content_url).then(r => r.blob()); out.push(t + '#' + await new Promise(res => { const fr = new FileReader(); fr.onload = () => res(fr.result.split(',')[1]); fr.readAsDataURL(b); })); } return out.join('@@'); };
window.__sl = (K, S, n) => 'K_' + K + '_' + String(n).padStart(2, '0') + '|' + S.slice(n * 850000, (n + 1) * 850000) + '|END';
window.__multi = async (ids, W = 1800, cols = 2, q = 0.8) => { const ims = []; for (const id of ids) { const g = await __api('/v1/content/generations/' + id); ims.push(await createImageBitmap(await __of(g.content_url).then(r => r.blob()))); } const cw = W / cols, ch = cw * ims[0].height / ims[0].width, rows = Math.ceil(ims.length / cols); const c = document.createElement('canvas'); c.width = W; c.height = ch * rows; const x = c.getContext('2d'); ims.forEach((im, i) => { x.drawImage(im, (i % cols) * cw, Math.floor(i / cols) * ch, cw, ch); }); return c.toDataURL('image/jpeg', q); };
try { window.__A = JSON.parse(sessionStorage.getItem('__A') || '{}'); window.__3D_ASSETS = (window.__3D_ASSETS || []).concat(Object.entries(window.__A).filter(([k]) => k.startsWith('anim')).map(([, v]) => v)); } catch (e) {}
