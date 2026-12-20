(() => {
    "use strict";
    function bind(section) {
        const track=section.querySelector(".lbr-track");
        const videos=Array.from(track.querySelectorAll("video"));
        const arrows=section.querySelectorAll("[data-step]");
        function update(){
            arrows[0].disabled=track.scrollLeft<=1;
            arrows[1].disabled=track.scrollLeft+track.clientWidth>=track.scrollWidth-1;
        }
        const reduced=()=>window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        arrows.forEach(btn=>btn.addEventListener("click",()=>{
            const step=track.firstElementChild.offsetWidth+parseFloat(getComputedStyle(track).columnGap);
            track.scrollBy({left:Number(btn.dataset.step)*step,behavior:reduced()?"auto":"smooth"});
        }));
        track.addEventListener("scroll",update,{passive:true});
        window.addEventListener("resize",update);
        update();
        let auto=!reduced() && !navigator.connection?.saveData;
        let current=null;
        function pause(v){
            v.pause();
            v.muted=true;
            if(current===v) current=null;
        }
        async function play(v){
            if(current && current!==v) pause(current);
            current=v;
            if(!v.hasAttribute("src")) v.src=v.dataset.src;
            try {await v.play();}
            catch(e){
                if(current===v && e.name!=="AbortError"){
                    current=null;
                    if(e.name!=="NotAllowedError") v.parentNode.querySelector(".lbr-msg").textContent="Video unavailable. You can still view the product.";
                }
            }
        }
        const observer="IntersectionObserver" in window ? new IntersectionObserver(entries=>{
            for(const entry of entries){
                const v=entry.target;
                if(entry.intersectionRatio<0.45) pause(v);
                else if(auto && entry.intersectionRatio>=0.6 && !document.hidden){
                    auto=false;
                    play(v);
                }
            }
        },{threshold:[0,0.45,0.6]}) : null;
        videos.forEach(v=>{
            const box=v.parentNode, btn=box.querySelector(".lbr-play"), sound=box.querySelector(".lbr-sound");
            v.muted=true;
            const toggle=()=>{
                auto=false;
                if(v.paused) play(v); else pause(v);
            };
            btn.addEventListener("click",toggle);
            v.addEventListener("click",toggle);
            v.addEventListener("playing",()=>{
                box.querySelector(".lbr-msg").textContent="";
                btn.textContent="Ⅱ";
                btn.setAttribute("aria-label","Pause video");
            });
            v.addEventListener("pause",()=>{
                btn.textContent="▶";
                btn.setAttribute("aria-label","Play video");
            });
            if(sound){
                sound.addEventListener("click",()=>{
                    v.muted=!v.muted;
                    auto=false;
                    if(v.paused) play(v);
                });
                v.addEventListener("volumechange",()=>{
                    sound.textContent=v.muted?"Sound off":"Sound on";
                    sound.setAttribute("aria-label",v.muted?"Unmute":"Mute");
                });
            }
            observer?.observe(v);
        });
        const stop=()=>videos.forEach(pause);
        document.addEventListener("visibilitychange",()=>{if(document.hidden)stop();});
        window.addEventListener("pagehide",stop);
    }
    const start=()=>document.querySelectorAll(".lbr").forEach(bind);
    if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",start);
    else start();
})();
