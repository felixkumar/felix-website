const assert = require("node:assert/strict");
const vm = require("node:vm");
const src = require("node:fs").readFileSync(require("node:path").join(__dirname,"../static/src/search.js"),"utf8");
class Element {
    constructor(){this.children=[];this.dataset={};this.value="";}
    setAttribute(k,v){this[k]=v}
    removeAttribute(k){delete this[k]}
    append(...els){this.children.push(...els)}
    replaceChildren(){this.children=[]}
    addEventListener(k,h){this[k]=h}
    click(){this.clicked=true}
    scrollIntoView(){}
}
const input=new Element(), form=input.form=new Element(), window=new Element(), document=new Element();
document.createElement=()=>new Element();
document.querySelectorAll=()=>[input];
let fire;
const requests=[];
vm.runInNewContext(src,{document,window,AbortController,clearTimeout(){},setTimeout(fn,delay){if(delay===260)fire=fn;},fetch:(url,options)=>new Promise(resolve=>requests.push(data=>resolve({ok:true,json:async()=>data})))});
const panel=form.children[0];
function issue(q){input.value=q;input.input();return fire()}
function key(k){input.keydown({key:k,preventDefault(){}})}
(async()=>{
 input.value="r";input.input();assert.equal(fire,undefined);
 const a=issue("ri"),b=issue("rice");
 requests[1]({result:{categories:[],products:[{name:"Rice",url:"/shop/rice-1"}]}});
 await b;
 requests[0]({result:{categories:[],products:[]}});await a;
 assert.equal(panel.children[1].href,"/shop/rice-1");
 key("ArrowDown");key("Enter");assert(panel.children[1].clicked);
 key("Escape");assert(panel.hidden);
 const c=issue("milk & tea");requests[2]({error:{}});await c;
 assert.equal(panel.children.at(-1).href,"/shop?search=milk%20%26%20tea");
 const d=issue("apple");key("Escape");requests[3]({result:{categories:[],products:[]}});await d;
 assert(panel.hidden);console.log("Search interaction checks passed");
})();
