import os,io,sys,json,hashlib,secrets,base64,string
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

SRC=os.environ.get('WORKLOG_SRC','/home/user/worklog/index.html')
OUT=os.environ.get('WORKLOG_OUT',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ITER=600000
PP=sys.argv[1]

src=io.open(SRC,encoding='utf-8').read()
SEED=os.environ.get('WORKLOG_SEED')
if SEED:
    seed=json.dumps(json.load(io.open(SEED,encoding='utf-8')),ensure_ascii=False,separators=(',',':'))
    seed=seed.replace('</','<\\/')
    tag='<title>'
    i=src.index(tag)
    src=src[:i]+'<script>window.__WLSEED__='+seed+';</script>\n'+src[i:]
    print('seeded',len(seed),'chars')
ver=hashlib.sha256(src.encode('utf-8')).hexdigest()[:12]
i=src.index('<title>')
src=src[:i]+'<script>window.__WLVER__="'+ver+'";</script>\n'+src[i:]
app=src.encode('utf-8')
salt=secrets.token_bytes(16); iv=secrets.token_bytes(12)
kdf=PBKDF2HMAC(algorithm=hashes.SHA256(),length=32,salt=salt,iterations=ITER)
key=kdf.derive(PP.encode('utf-8'))
ct=AESGCM(key).encrypt(iv,app,None)
blob=b'WLG1'+ITER.to_bytes(4,'big')+salt+iv+ct
io.open(OUT+'/app.enc','wb').write(blob)
io.open(OUT+'/version.json','w',encoding='utf-8').write(json.dumps({'v':ver}))

manifest={
 "name":"제품개발팀 업무일지","short_name":"업무일지","lang":"ko",
 "start_url":"./","scope":"./","display":"standalone","orientation":"portrait-primary",
 "background_color":"#0b0b0d","theme_color":"#0b0b0d",
 "icons":[
  {"src":"icon-192.png","sizes":"192x192","type":"image/png","purpose":"any"},
  {"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"any"},
  {"src":"icon-maskable-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]}
io.open(OUT+'/manifest.webmanifest','w',encoding='utf-8').write(json.dumps(manifest,ensure_ascii=False,indent=1))

sw=r'''const V='V__VER__';
const A=['./','./index.html','./app.enc','./manifest.webmanifest','./icon-192.png','./icon-512.png','./icon-180.png','./icon-maskable-512.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(V).then(c=>c.addAll(A)).catch(()=>{}))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
 if(/version\.json$/.test(u.pathname)){e.respondWith(fetch(r,{cache:'no-store'}).catch(()=>new Response('{}',{headers:{'Content-Type':'application/json'}})));return}
 e.respondWith(caches.open(V).then(async c=>{const hit=await c.match(r,{ignoreSearch:true});
  const net=fetch(r).then(res=>{if(res&&res.ok)c.put(r,res.clone());return res}).catch(()=>null);
  return hit||(await net)||new Response('offline',{status:503})}))});
'''.replace('__VER__',ver)
io.open(OUT+'/sw.js','w',encoding='utf-8').write(sw)

loader=r'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>제품개발팀 업무일지</title>
<meta name="robots" content="noindex,nofollow">
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#0b0b0d">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="업무일지">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="icon" href="icon-192.png">
<style>
:root{color-scheme:dark}
*{box-sizing:border-box}
html,body{height:100%}
body{margin:0;background:#0b0b0d;color:#f1f2f4;font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic",system-ui,sans-serif;
 display:grid;place-items:center;padding:24px calc(24px + env(safe-area-inset-right)) calc(24px + env(safe-area-inset-bottom)) calc(24px + env(safe-area-inset-left))}
.w{width:100%;max-width:340px;text-align:center}
img.lg{width:72px;height:72px;border-radius:22px;display:block;margin:0 auto 18px}
h1{font-size:19px;margin:0 0 6px;font-weight:700;letter-spacing:-.2px}
p.s{font-size:13px;line-height:1.6;color:#a8acb5;margin:0 0 22px}
input[type=password],input[type=text]{width:100%;padding:13px 14px;font-size:16px;border-radius:12px;border:1px solid #2b2b31;background:#151518;color:#f1f2f4;outline:none;text-align:center;letter-spacing:1px}
input:focus{border-color:#ff8c4d}
button{width:100%;margin-top:10px;padding:13px;font-size:15px;font-weight:700;border:0;border-radius:12px;background:#ff8c4d;color:#161008;cursor:pointer}
button:disabled{opacity:.55;cursor:default}
.rm{display:flex;align-items:center;justify-content:center;gap:7px;margin-top:14px;font-size:13px;color:#a8acb5}
.rm input{width:16px;height:16px;accent-color:#ff8c4d}
.msg{min-height:20px;margin-top:12px;font-size:13px;color:#ff7b74}
.hint{margin-top:26px;font-size:12px;line-height:1.7;color:#6f737c}
</style></head><body>
<div class="w">
 <img class="lg" src="icon-192.png" alt="">
 <h1>제품개발팀 업무일지</h1>
 <p class="s">기기에 저장된 암호를 입력하면 잠금이 풀립니다.<br>내용은 이 기기 안에서만 복호화됩니다.</p>
 <form id="f" autocomplete="off">
  <input id="pp" type="password" inputmode="text" autocapitalize="characters" autocomplete="current-password" placeholder="접속 암호" aria-label="접속 암호">
  <button id="go" type="submit">열기</button>
 </form>
 <div class="msg" id="m" role="status"></div>
 <div class="hint">아이폰: 사파리에서 공유 → <b>홈 화면에 추가</b><br>안드로이드: 크롬 메뉴 → <b>앱 설치</b></div>
</div>
<script>
const $=i=>document.getElementById(i),KEY='wl-pp';
addEventListener('beforeinstallprompt',e=>{e.preventDefault();window.__BIP__=e});
let blob=null;
const grab=()=>blob||(blob=fetch('app.enc',{cache:'no-cache'}).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}));
grab().catch(()=>{});
if('serviceWorker' in navigator && (location.protocol==='https:'||['localhost','127.0.0.1'].includes(location.hostname)))
 navigator.serviceWorker.register('sw.js',{updateViaCache:'none'}).then(r=>{try{r.update()}catch(e){}}).catch(()=>{});
async function unlock(pp,quiet){
 $('m').textContent=quiet?'':'여는 중…';
 let buf;try{buf=await grab()}catch(e){blob=null;$('m').textContent='앱 파일을 불러오지 못했습니다. 연결을 확인해 주세요.';return false}
 const b=new Uint8Array(buf);
 if(String.fromCharCode(...b.slice(0,4))!=='WLG1'){$('m').textContent='앱 파일이 손상되었습니다.';return false}
 const it=new DataView(buf).getUint32(4),salt=b.slice(8,24),iv=b.slice(24,36),ct=b.slice(36);
 try{
  const km=await crypto.subtle.importKey('raw',new TextEncoder().encode(pp),'PBKDF2',false,['deriveKey']);
  const k=await crypto.subtle.deriveKey({name:'PBKDF2',salt,iterations:it,hash:'SHA-256'},km,{name:'AES-GCM',length:256},false,['decrypt']);
  const pt=await crypto.subtle.decrypt({name:'AES-GCM',iv},k,ct);
  const html=new TextDecoder().decode(pt);
  try{sessionStorage.setItem(KEY,pp)}catch(e){}
  try{localStorage.setItem(KEY,pp)}catch(e){}
  document.open();document.write(html);document.close();
  return true;
 }catch(e){try{localStorage.removeItem(KEY)}catch(_){}
  $('m').textContent=quiet?'':'암호가 맞지 않습니다.';return false}
}
$('f').addEventListener('submit',async e=>{e.preventDefault();const g=$('go'),v=$('pp').value.trim();if(!v)return;
 g.disabled=true;const ok=await unlock(v,false);if(!ok&&document.body.contains(g))g.disabled=false});
function keyFromUrl(){
 const h=(location.hash||'').replace(/^#/,''),q=(location.search||'').replace(/^\?/,'');
 for(const part of (h+'&'+q).split('&')){const m=/^k=(.+)$/.exec(part);if(m){try{return decodeURIComponent(m[1])}catch(e){return m[1]}}}
 return ''}
(async()=>{
 const uk=keyFromUrl();
 if(uk){try{history.replaceState(null,'',location.pathname)}catch(e){}
  $('m').textContent='여는 중…';if(await unlock(uk,true))return;$('m').textContent='링크의 암호가 맞지 않습니다.'}
 let sv=null;try{sv=localStorage.getItem(KEY)}catch(e){}
 if(!sv){try{sv=sessionStorage.getItem(KEY)}catch(e){}}
 if(sv){$('m').textContent='여는 중…';if(await unlock(sv,true))return;$('m').textContent=''}
 $('pp').focus()})();
</script>
</body></html>
'''
io.open(OUT+'/index.html','w',encoding='utf-8').write(loader)
io.open(OUT+'/.nojekyll','w').write('')
print('ver',ver,'enc bytes',len(blob),'app bytes',len(app))
