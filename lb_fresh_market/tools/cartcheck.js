const assert=require('assert');
let click,mode='normal',calls=[];
global.document={addEventListener:(k,h)=>{if(k==='click')click=h},querySelectorAll:()=>[count]};
const count={},out={},msg={},add={},counter={querySelector:()=>out};
const box={dataset:{product:'16',qty:'0',line:'0'},querySelectorAll:()=>[],querySelector:k=>({'.lb-counter':counter,'.lb-message':msg,'.lb-add':add})[k],getAttribute(){return this.busy},setAttribute(k,v){this.busy=v}};
global.fetch=async(url,o)=>{
 assert.equal(url,'/shop/cart/update_json');
 const p=JSON.parse(o.body).params;calls.push(p);
 if(mode==='fail')throw Error();
 let n=p.set_qty??(Number(box.dataset.qty)+1);
 return {ok:true,json:async()=>({result:mode==='warning'?{quantity:0,warning:'Sold out'}:{line_id:7,quantity:n,cart_quantity:n}})};
};
require('../static/src/store.js');
function tap(change){click({target:{closest:()=>({dataset:{change},closest:()=>box})},preventDefault(){}})}
const tick=()=>new Promise(r=>setImmediate(r));
(async()=>{
 tap(1);tap(1);await tick();assert.equal(calls.length,1);assert.equal(count.textContent,'1');assert(add.hidden);
 tap(1);await tick();assert.equal(calls[1].line_id,7);assert.equal(out.textContent,'2');
 tap(-1);await tick();assert.equal(calls[2].set_qty,1);assert.equal(count.textContent,'1');
 tap(-1);await tick();assert.equal(calls[3].set_qty,0);assert(!add.hidden);assert(counter.hidden);
 mode='warning';tap(1);await tick();assert.equal(msg.textContent,'Sold out');
 mode='fail';tap(1);await tick();assert(msg.textContent.startsWith('Could not'));assert.equal(box.busy,'false');
 console.log('mock checks passed');
})();
