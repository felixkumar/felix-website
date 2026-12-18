(() => {
    "use strict";
    const numbers = {
        one:1,two:2,three:3,four:4,five:5,ten:10,half:0.5,
        "ஒரு":1,"ஒன்று":1,"இரண்டு":2,"ரெண்டு":2,"மூன்று":3,"நான்கு":4,"ஐந்து":5,"பத்து":10,"அரை":0.5
    };
    function normalize(text) {
        const words = text.toLowerCase().replace(/[.,!?।]+$/u,"").trim()
            .replace(/\bhalf (?:a |of a )?/g,"half ")
            .replace(/(\d)(kg|ml|kilograms?|litres?|liters?|கிலோ|லிட்டர்|கிராம்|மிலி)/gu,"$1 $2")
            .split(/\s+/);
        const out = [];
        for (let i=0;i<words.length;i++) {
            const w=words[i], next=words[i+1];
            const n=Object.prototype.hasOwnProperty.call(numbers,w)?numbers[w]:Number(w);
            const unit=/^(kg|kilos?|kilograms?|கிலோ)$/.test(next)?"kg":
                /^(l|litres?|liters?|லிட்டர்)$/.test(next)?"l":
                /^(ml|milliliters?|millilitres?|மிலி)$/.test(next)?"ml":
                /^(g|grams?|கிராம்)$/.test(next)?"g":"";
            if (unit && Number.isFinite(n) && n>0) {
                out.push(n===0.5 && unit==="l"?"500ml":n===0.5 && unit==="kg"?"500g":n+unit);
                i++;
            } else out.push(w);
        }
        return out.join(" ");
    }
    function bind(input) {
        const form=input.form;
        if (!form || form.dataset.lbVoice) return;
        form.dataset.lbVoice="1";
        const group=document.createElement("span");
        group.className="lbv";
        group.innerHTML='<select aria-label="Voice language"><option value="ta-IN">தமிழ்</option><option value="en-IN">EN</option></select><button type="button" aria-label="Voice search" title="Voice search · குரல் தேடல்"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="9" y="2" width="6" height="13" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v4M9 22h6"/></svg></button>';
        input.after(group);
        const lang=group.querySelector("select"), btn=group.querySelector("button");
        const status=document.createElement("span");
        status.className="lbv-status";
        status.setAttribute("role","status");
        form.append(status);
        let active, timer, hide;
        function tell(s) {
            clearTimeout(hide);
            status.textContent=s;
            if (!active && s) hide=setTimeout(()=>status.textContent="",5500);
        }
        function finish(s) {
            const r=active;
            active=null;
            clearTimeout(timer);
            lang.disabled=false;
            btn.setAttribute("aria-pressed","false");
            btn.setAttribute("aria-label","Voice search");
            tell(s);
            if (r) { try { r.abort(); } catch {} }
        }
        btn.addEventListener("click",()=>{
            if (active) return finish("");
            const Speech=window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!window.isSecureContext || !Speech) {
                tell("Voice unavailable here. Type your search · தட்டச்சு செய்யவும்");
                input.focus();
                return;
            }
            try {
                const r=new Speech();
                active=r;
                r.lang=lang.value;
                r.continuous=false;
                r.interimResults=false;
                lang.disabled=true;
                btn.setAttribute("aria-pressed","true");
                btn.setAttribute("aria-label","Cancel voice search");
                tell(r.lang==="ta-IN"?"பேசுங்கள்… மீண்டும் தட்டினால் ரத்து":"Listening… Tap again to cancel");
                r.onresult=e=>{
                    if (active!==r) return;
                    const query=normalize(e.results[e.resultIndex][0].transcript);
                    if (!query) return finish("Please try again · மீண்டும் முயற்சிக்கவும்");
                    finish("");
                    input.value=query;
                    input.focus();
                    input.dispatchEvent(new Event("input",{bubbles:true}));
                };
                r.onerror=e=>{
                    if (active!==r) return;
                    const errors={
                        "not-allowed":"Allow microphone access or type your search.",
                        "service-not-allowed":"Voice service blocked. Type your search.",
                        "audio-capture":"Microphone unavailable. Type your search.",
                        "network":"Voice service unavailable. Check your connection.",
                        "language-not-supported":"Try another language or type your search."
                    };
                    finish(errors[e.error] || "Please try again · மீண்டும் முயற்சிக்கவும்");
                };
                r.onend=()=>{if (active===r) finish("No speech detected. Try again.");};
                timer=setTimeout(()=>finish("Timed out. Tap the microphone to retry."),15000);
                r.start();
            } catch { finish("Could not start microphone. Type your search."); }
        });
        const cancel=()=>finish("");
        input.addEventListener("input",cancel);
        form.addEventListener("submit",cancel);
        document.addEventListener("keydown",e=>{if(e.key==="Escape") cancel();});
        window.addEventListener("pagehide",cancel);
        document.addEventListener("visibilitychange",()=>{if(document.hidden) cancel();});
    }
    function init(){
        document.querySelectorAll('.lb-tools form[role="search"] input[name="search"]').forEach(bind);
    }
    if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",init);
    else init();
})();
