/* Corre preparar.py dentro del navegador. Los trabajos viven en IndexedDB; el PDF de cada uno se carga solo cuando se abre. */
const PY='py/0.29.4/', ARCHIVOS=['preparar/preparar.py','preparar/recortes.py','preparar/portada.py','preparar/rotulos.npz','preparar/textos.js','claves/comun.py','muestra/index.html'];
importScripts(PY+'pyodide.js');
let py,bd,enUso=null;const cola=[];let ocupado=true;
const T='/app/preparar/trabajos/',VER='/app/preparar/coleccion/';

const pedido=r=>new Promise((ok,mal)=>{r.onsuccess=()=>ok(r.result);r.onerror=()=>mal(r.error)});
function abrirBase(){const r=indexedDB.open('preparador',1);r.onupgradeneeded=()=>{r.result.createObjectStore('obras');r.result.createObjectStore('pdf')};return pedido(r)}
/* solo se da por guardado cuando la base confirma la transacción entera */
const escribir=fn=>new Promise((ok,mal)=>{const t=bd.transaction(['obras','pdf'],'readwrite',{durability:'strict'});t.oncomplete=ok;t.onabort=t.onerror=()=>mal(t.error);fn(t.objectStore('obras'),t.objectStore('pdf'))});
const leerObra=id=>py.FS.readFile(T+id+'/obra.json',{encoding:'utf8'});

async function traerPdf(id){
  if(enUso===id)return;
  const pdf=await pedido(bd.transaction('pdf').objectStore('pdf').get(id));if(!pdf)return;
  if(enUso)soltarPdf();
  py.FS.writeFile(T+id+'/obra.pdf',new Uint8Array(pdf));enUso=id;
}
function soltarPdf(){py.runPython('P.documento.cache_clear()');try{py.FS.unlink(T+enUso+'/obra.pdf')}catch{}enUso=null}

function correr(metodo,url,datos){
  const f=py.globals.get('pedir_web'),r=f(metodo,url,datos),[codigo,cuerpo,tipo,cab]=r.toJs({dict_converter:Object.fromEntries});
  r.destroy();f.destroy();return{codigo,cuerpo,tipo,cab};
}
const fallo=(codigo,error)=>({codigo,cuerpo:new TextEncoder().encode(JSON.stringify({error})),tipo:'application/json',cab:{}});

async function atender({metodo,url,datos}){
  const ruta=url.split('?')[0],id=/^\/api\/([a-z0-9-]+)/.exec(ruta)?.[1];
  if(metodo==='POST'&&ruta===`/api/${id}/borrar`){
    await escribir((o,p)=>{o.delete(id);p.delete(id)});if(enUso===id)soltarPdf();py.runPython('import shutil');py.globals.get('shutil').rmtree(T+id,true);
    if(self.caches&&(await claves()).some(([,f])=>f.startsWith(id+'/'))){await traer(f=>f.endsWith('datos.js'));py.globals.get('shutil').rmtree(VER+id,true);py.runPython('P.lista()');await mostrar(id)}
    return{codigo:200,cuerpo:new TextEncoder().encode('{}'),tipo:'application/json',cab:{}};
  }
  if(id&&!['nuevo','trabajos'].includes(id))await traerPdf(id);
  /* si la base falla, la obra vuelve a como estaba: la pantalla dirá que no se guardó */
  if(metodo==='POST'&&ruta.endsWith('/exportar'))await traer(f=>f.endsWith('datos.js'));if(ruta==='/coleccion.zip')await traer(()=>true);
  const guarda=metodo==='POST'&&ruta===`/api/${id}`&&id!=='nuevo',antes=guarda?leerObra(id):null,r=correr(metodo,url,datos);
  if(r.codigo!==200)return r;
  try{
    if(guarda)await escribir(o=>o.put(leerObra(id),id));
    if(ruta==='/api/nuevo'){
      const n=JSON.parse(new TextDecoder().decode(r.cuerpo)).id,pdf=py.FS.readFile(T+n+'/obra.pdf');
      try{await escribir((o,p)=>{o.put(leerObra(n),n);p.put(pdf.buffer,n)})}catch(e){py.runPython('import shutil');py.globals.get('shutil').rmtree(T+n,true);throw e}
      if(enUso)soltarPdf();enUso=n;
    }
  }catch(e){if(guarda)py.FS.writeFile(T+id+'/obra.json',antes);return fallo(507,e?.name==='QuotaExceededError'?'no queda espacio en el navegador':'el navegador no dejó guardar')}
  if(ruta.endsWith('/exportar'))await mostrar(id);
  return r;
}
/* Lo exportado queda en la caché que lee sw.js: se ve en otra pestaña y sigue ahí al volver otro día.
   Al arrancar solo se trae la lista de obras; el resto, cuando hace falta para rehacerla o para el ZIP. */
const DIR=new URL('ver/',location.href).href;
const claves=async()=>(await(await caches.open('ver')).keys()).filter(k=>k.url.startsWith(DIR)).map(k=>[k,decodeURIComponent(k.url.slice(DIR.length))]);
async function traer(cuales){
  if(!self.caches)return;const c=await caches.open('ver');
  for(const[k,f]of await claves())if(cuales(f)&&!py.FS.analyzePath(VER+f).exists){py.FS.mkdirTree((VER+f).replace(/\/[^/]*$/,''));py.FS.writeFile(VER+f,new Uint8Array(await(await c.match(k)).arrayBuffer()))}
}
async function mostrar(id){
  if(!self.caches)return;const c=await caches.open('ver'),tipos={html:'text/html;charset=utf-8',js:'text/javascript;charset=utf-8',png:'image/png',jpg:'image/jpeg'};
  for(const[k,f]of await claves())if(f.startsWith(id+'/'))await c.delete(k);
  const poner=async(d,todo)=>{for(const n of py.FS.readdir(VER+d)){if(n[0]==='.')continue;const f=d+n;if(py.FS.isDir(py.FS.stat(VER+f).mode)){if(todo||n===id)await poner(f+'/',true)}else await c.put(DIR+f,new Response(py.FS.readFile(VER+f),{headers:{'Content-Type':tipos[n.split('.').pop()]||'application/octet-stream'}}))}};
  await poner('',false);
}

/* una petición a la vez; las miniaturas de página esperan a que no haya otra cosa */
async function turno(){
  if(ocupado)return;ocupado=true;
  while(cola.length){
    const i=cola.findIndex(m=>!m.url.includes('dpi=20')),[m]=cola.splice(Math.max(0,i),1);let r;
    try{r=await atender(m)}catch(e){console.error(e);r=fallo(500,'error interno: '+(e?.message||e))}
    postMessage({n:m.n,...r},[r.cuerpo.buffer]);
    await new Promise(s=>setTimeout(s));
  }
  ocupado=false;
}
onmessage=e=>{cola.push(e.data);turno()};

(async()=>{
  const paso=(hecho,que)=>postMessage({paso:hecho,que});
  try{
    paso(.05,'programa');py=await loadPyodide({indexURL:PY});
    paso(.3,'programa');await py.loadPackage(['numpy','opencv-python']);
    paso(.6,'lector');await py.loadPackage(new URL(PY+'pymupdf-1.28.2-cp313-abi3-pyemscripten_2025_0_wasm32.whl',location.href).href);
    paso(.85,'arranque');
    await Promise.all(ARCHIVOS.map(async f=>{const r=await fetch(f==='preparar/textos.js'?'textos.js':'app/'+f);if(!r.ok)throw Error(f+' '+r.status);const b=new Uint8Array(await r.arrayBuffer());py.FS.mkdirTree('/app/'+f.replace(/\/[^/]*$/,''));py.FS.writeFile('/app/'+f,b)}));
    py.FS.mkdirTree(T);py.FS.mkdirTree(VER);
    bd=await abrirBase();
    const o=bd.transaction('obras').objectStore('obras'),[ids,obras]=await Promise.all([pedido(o.getAllKeys()),pedido(o.getAll())]);
    await traer(f=>f==='obras.js');
    ids.forEach((id,i)=>{py.FS.mkdirTree(T+id);py.FS.writeFile(T+id+'/obra.json',obras[i])});
    py.runPython(`
import sys; sys.path.insert(0, '/app/preparar')
import preparar as P
from pyodide.ffi import to_js
def pedir_web(metodo, url, datos):
    c, b, t, h = P.pedir(metodo, url, datos.to_bytes() if datos else b'')
    return [c, to_js(b), t, h]
`);
    ocupado=false;postMessage({listo:true});turno();
  }catch(e){console.error(e);postMessage({roto:String(e?.message||e)})}
})();
