/* Solo en la versión web: arranca el motor y contesta en lugar del servidor local. */
const MOTOR=(()=>{
  let w,n=0;const esperan=new Map();let listo,roto;const arrancado=new Promise((ok,mal)=>{listo=ok;roto=mal});
  async function arrancar(alAvanzar){
    /* dos pestañas a la vez se pisarían los cambios */
    if(navigator.locks&&!await new Promise(ok=>navigator.locks.request('preparador',{ifAvailable:true},c=>{ok(!!c);return c&&new Promise(()=>{})})))throw Error('otra pestaña');
    /* primero sw.js, para que lo que se baje quede guardado de una vez */
    if(navigator.serviceWorker)await Promise.race([navigator.serviceWorker.register('sw.js').then(()=>navigator.serviceWorker.controller||new Promise(ok=>navigator.serviceWorker.addEventListener('controllerchange',ok,{once:true}))).catch(()=>{}),new Promise(ok=>setTimeout(ok,4000))]);
    w=new Worker('motor.js');
    w.onerror=e=>roto(Error(e.message||'motor'));
    w.onmessage=({data:d})=>{
      if(d.listo)return listo();if(d.roto)return roto(Error(d.roto));if(d.que)return alAvanzar(d.paso,d.que);
      esperan.get(d.n)(new Response(d.cuerpo,{status:d.codigo,headers:{'Content-Type':d.tipo,...d.cab}}));esperan.delete(d.n);
    };
    await arrancado;
  }
  async function pedir(url,{method='GET',body}={}){
    const datos=body===undefined?null:new Uint8Array(await new Response(body).arrayBuffer());
    return new Promise(ok=>{esperan.set(++n,ok);w.postMessage({n,metodo:method,url,datos},datos?[datos.buffer]:[])});
  }
  return{arrancar,fetch:pedir,permanente:()=>navigator.storage?.persist?.().catch(()=>{})};
})();
