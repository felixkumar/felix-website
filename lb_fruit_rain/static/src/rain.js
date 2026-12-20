(() => {
    "use strict";
    const source = "/lb_fruit_rain/static/src/harvest.webp";
    async function welcome() {
        const options = document.getElementById("lb-harvest-options");
        const reduced = matchMedia("(prefers-reduced-motion: reduce)");
        if (!options || !Element.prototype.animate || reduced.matches || document.hidden ||
            navigator.connection?.saveData || document.body.classList.contains("editor_enable") ||
            document.getElementById("lb-harvest-rain")) return;
        const cfg = options.dataset;
        const small = innerWidth < 768;
        const count = Math.min(small ? 8 : 14,Number(small ? cfg.mobile : cfg.count));
        const duration = Math.min(3500,Math.max(1800, Number(cfg.duration) || 2500));
        if (!(count > 0) || cfg.mix === "off") return;
        const key = "lb-harvest-v1-" + cfg.site;
        if (cfg.frequency === "session") {
            try { if (sessionStorage.getItem(key)) return; } catch {}
        }
        const layer = document.createElement("div");
        layer.id = "lb-harvest-rain";
        layer.setAttribute("aria-hidden","true");
        let done = false;
        const events = ["pointerdown","keydown","wheel","touchstart","pagehide","scroll"];
        function stop() {
            done = true;
            clearTimeout(timer);
            layer.remove();
            events.forEach(name=>window.removeEventListener(name,stop,true));
            document.removeEventListener("visibilitychange",stop);
            reduced.removeEventListener?.("change",stop);
        }
        let timer = setTimeout(stop,1800);
        events.forEach(name=>window.addEventListener(name,stop,{capture:true,passive:true}));
        document.addEventListener("visibilitychange",stop);
        reduced.addEventListener?.("change",stop);
        const image = new Image();
        image.src = source;
        try {await image.decode();} catch {stop();return;}
        if(done) return;
        clearTimeout(timer);
        timer = setTimeout(stop,duration+30);
        if(cfg.frequency==="session"){
            try {sessionStorage.setItem(key,"1");} catch {}
        }
        const random = Math.random;
        const start = Math.floor(random()*3);
        const width = innerWidth, height = innerHeight;
        document.body.append(layer);
        for(let i=0;i<count;i++){
            const piece = document.createElement("i");
            const row = cfg.mix==="veg" ? 1 : cfg.mix==="fruit" ? 0 : i%2;
            const col = (start + (cfg.mix==="mixed" ? Math.floor(i/2) : i))%3;
            const size = Math.round((small ? 39 : 54) + random()*(small ? 17 : 32));
            const x = (width-size)*(i+.25+.5*random())/count;
            const drift = Math.min(52,width*.055)*(i%2 ? -1 : 1);
            const spin = (random()>.5 ? 1 : -1)*(65+random()*125);
            const angle = random()*60-30;
            const delay = duration*(.23*random());
            piece.style.cssText="width:"+size+"px;height:"+size+"px;left:"+x+"px";
            piece.style.backgroundImage='url("'+source+'")';
            piece.style.backgroundPosition=col*50+"% "+row*100+"%";
            layer.append(piece);
            const frames = Array.from({length:21},(_,n)=>{
                const t=n/20;
                const y=-size+(height+size*1.5)*(.34*t+.66*t*t);
                const side=drift*Math.sin(t*Math.PI*1.35);
                return {transform:"translate3d("+side+"px,"+y+"px,0) rotate("+(angle+spin*t)+"deg)",
                    opacity:Math.min(1,t*8,(1-t)*5)};
            });
            piece.animate(frames,{delay,duration:duration-delay-duration*.12*random(),easing:"linear"});
        }
    }
    if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",welcome,{once:true});
    else welcome();
})();
