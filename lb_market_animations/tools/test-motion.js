const assert=require("node:assert/strict"),vm=require('node:vm'),fs=require('fs');
const src=fs.readFileSync(require('node:path').join(__dirname,'../static/src/motion.js'),'utf8');
function test(reduced=false,stop=''){
 let deck,obs,searchTick,scheduled,fx=0;
 class El {
  constructor(){this.dataset={};this.children=[];this.classList={add(){},toggle:(k,v)=>this.away=v,contains:()=>false};this.style={};this.isConnected=true}
  append(...children){this.children.push(...children)}
  before(el){deck=el}
  setAttribute(k,v){this[k]=v}
  getAttribute(k){return this[k]}
  addEventListener(k,f){this[k]=f}
  matches(k){return this.sel===k}
  animate(){fx++;return {finished:Promise.resolve()}}
 }
 const root=new El(), hero=new El(),tea=new El(),search=new El(),basket=new El(),opts=new El();
 opts.dataset.stop=stop;
 const lookup={'.lb-hero':hero,'.lb-tea':tea,'.lb-tools .lb-action':basket,'.lb-tools input[type="search"]':search,'#lb-breakfast .lb-am-photo img':{src:"meal"},'.lb-play a, .lb-play-link':{href:"play"}};
 root.querySelector=s=>lookup[s];
 const document={readyState:'complete',querySelector:s=>s==='#lb-motion-options'?opts:root,createElement:()=>new El(),body:new El(),addEventListener(){}};
 vm.runInNewContext(src,{document,window:{},setTimeout:f=>scheduled=f,clearTimeout:()=>scheduled=null,setInterval:f=>searchTick=f,matchMedia:()=>({matches:reduced,addEventListener(){}}),MutationObserver:class{constructor(f){obs=f}observe(){}}});
 if(stop==='all'){assert(!deck&&!obs);return}
 assert.equal(deck.children.length,5);
 const [first,second,,,controls]=deck.children;
 assert(!first.away && second.away);
 if(reduced)assert(!scheduled);else scheduled();
 if(!reduced)assert(first.away&&!second.away);
 deck.focusin({target:controls.children[3]});controls.children[3].click();assert(!scheduled||reduced);
 searchTick();assert.equal(!!search.placeholder,!reduced);
 const box=new El();box.sel='.lb-basket-control';box.closest=()=>({querySelector:()=>null});
 const start=fx;
 for(const qty of [0,1,0]){box.dataset.qty=qty;obs([{target:box,attributeName:'data-qty',oldValue:'0'}])}
 assert.equal(fx-start,reduced?0:1);
 const btn=new El();btn.sel='.lb-heart';btn['aria-pressed']='true';btn.dataset.pending='1';
 obs([{target:btn,attributeName:'aria-pressed',oldValue:'false'}]);
 assert.equal(fx-start,reduced?0:2);
}
test();test(true);test(false,'all');console.log('Mock motion checks passed');
