/* Deja el programa en el navegador para abrirlo sin internet, y muestra la clave exportada (ver/).
   py/ no cambia nunca dentro de una versión: se baja una vez. Lo demás se pide siempre a la red y la copia solo sirve si no hay. */
const RAIZ=new URL('./',location.href).href, PIEZAS='piezas-0.29.4';
oninstall=()=>skipWaiting();
onactivate=e=>e.waitUntil((async()=>{for(const c of await caches.keys())if(c.startsWith('piezas-')&&c!==PIEZAS)await caches.delete(c);await clients.claim()})());
onfetch=e=>{
  const u=e.request.url.split(/[?#]/)[0];if(e.request.method!=='GET'||!u.startsWith(RAIZ)||u.endsWith('.mp4'))return; // el video va directo: Safari lo pide por partes y no debe ocupar la copia sin internet
  const r=u.slice(RAIZ.length);
  if(r.startsWith('ver/'))e.respondWith((async()=>await(await caches.open('ver')).match(u)||new Response('',{status:404}))());
  else if(r.startsWith('py/'))e.respondWith((async()=>{const c=await caches.open(PIEZAS),g=await c.match(u);if(g)return g;const n=await fetch(e.request);if(n.ok)await c.put(u,n.clone()).catch(()=>{});return n})());
  else e.respondWith((async()=>{const c=await caches.open('programa');try{const n=await fetch(u,{cache:'no-cache'});if(n.ok)await c.put(u,n.clone()).catch(()=>{});return n}catch(x){const g=await c.match(u);if(g)return g;throw x}})());
};
