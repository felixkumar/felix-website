const assert=require('node:assert/strict');
const code=require('fs').readFileSync(__dirname+'/static/src/smart.js','utf8');
const {suggestSpelling,smartLookup}=Function(code.slice(code.indexOf('const dictionary'),code.indexOf('function bind(input)'))+'return {suggestSpelling,smartLookup}')();
for(const [q,target] of Object.entries({mlik:"milk",rcie:"rice",choclate:"chocolate",biscut:"biscuit","mlik 500ml":"milk 500ml",arissi:"arisi","அரிசீ":"அரிசி",milk:"","500ml":"","mlik rcie":""})) assert.equal(suggestSpelling(q),target,q);
(async()=>{
    const empty={products:[],categories:[]}, hit={products:[{}],categories:[]};
    const calls=[];
    const result=await smartLookup('mlik',async q=>{calls.push(q);return q==='milk'?hit:empty});
    assert.deepEqual(calls,['mlik','milk']);
    assert.equal(result.corrected,'milk');
    assert.equal(await smartLookup('mlik',async()=>hit),hit);
    assert.equal(await smartLookup('mlik',async()=>empty),empty);
    console.log('All checks passed');
})();
