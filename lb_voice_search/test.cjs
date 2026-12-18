const assert=require('node:assert/strict');
class El extends EventTarget {
    dataset={};
    setAttribute(k,v){this[k]=v}
    querySelector(k){return k==='button'?button:lang}
    after(){}
    focus(){}
    append(el){this.status=el}
}
const input=new El(),button=new El(),lang=new El(),form=input.form=new El();
global.document=Object.assign(new El(),{createElement:()=>new El(),querySelectorAll:()=>[input]});
let speech,events=0;
global.window=Object.assign(new El(),{isSecureContext:true,webkitSpeechRecognition:class {
    start(){speech=this}
    abort(){this.aborted=true}
    say(transcript){this.onresult({results:[[{transcript}]],resultIndex:0})}
}});
require('./static/src/voice.js');
input.addEventListener('input',()=>events++);
const click=()=>button.dispatchEvent(new Event('click'));
for(const [language,phrase,query] of [['ta-IN','அரை லிட்டர் பால்','500ml பால்'],['ta-IN','இரண்டு கிலோ அரிசி','2kg அரிசி'],['en-IN','One kg rice','1kg rice'],['en-IN','half a litre milk','500ml milk']]){
    lang.value=language;
    click();assert.equal(speech.lang,language);speech.say(phrase);assert.equal(input.value,query);
}
assert.equal(events,4);
click();click();speech.say('late');assert.equal(input.value,'500ml milk');
click();speech.onerror({error:'not-allowed'});assert.match(form.status.textContent,/Allow/);
click();input.value='tea';input.dispatchEvent(new Event('input'));speech.say('late');assert.equal(input.value,'tea');
delete window.webkitSpeechRecognition;click();assert.match(form.status.textContent,/unavailable/);
window.dispatchEvent(new Event('pagehide'));
console.log('Voice tests passed');
