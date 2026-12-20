const assert=require("node:assert/strict");
let now=1000, next;
const time={}, head={}, grid={}, ended={hidden:true};
const clock={querySelector:()=>time};
const section={dataset:{seconds:"90061"},isConnected:true,
 querySelector:q=>({".lb-clock":clock,".lb-ended":ended,".lb-deal-head":head,".lb-deal-grid":grid})[q]};
require('node:vm').runInNewContext(require('node:fs').readFileSync(require('node:path').join(__dirname,'../static/src/timer.js'),'utf8'),{
 document:{readyState:'complete',querySelectorAll:()=>[section]},Date:{now:()=>now},setTimeout:fn=>next=fn
});
assert.equal(time.textContent,'1d 01:01:01');
now+=90060000;next();assert.equal(time.textContent,'00:00:01');
now+=1000;next();assert(grid.hidden && head.hidden && !ended.hidden);
console.log('Timer checks passed');
