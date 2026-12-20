(() => {
    "use strict";
    function init(){
        const root=document.querySelector(".lap-root");
        if (!root || document.body.classList.contains("editor_enable")) return;
        const pkg=root.dataset.package;
        if(matchMedia("(display-mode: standalone), (display-mode: fullscreen)").matches ||
            document.referrer.startsWith("android-app://"+pkg+"/")){
            root.hidden=true;
            document.querySelector(".lap-banner")?.setAttribute("hidden","");
            return;
        }
        const key="lb-app:"+pkg+":";
        const day=86400000;
        function dismissed(k){
            try {return Number(localStorage.getItem(key+k))>Date.now();}
            catch {return false;}
        }
        function remember(k,days){
            try {localStorage.setItem(key+k,String(Date.now()+days*day));}catch {}
        }
        const strip=root.querySelector(".lap-strip");
        const bar=root.querySelector(".lap-sticky");
        const dialog=root.querySelector("dialog");
        const android=/android/i.test(navigator.userAgent);
        const days=Number(root.dataset.days);
        let timer;
        function suppress(){
            clearTimeout(timer);
            remember("popup",days);
            if(bar) {bar.hidden=true;remember("bar",days);}
            if(dialog?.open) dialog.close();
        }
        if(strip){
            strip.hidden=dismissed("strip");
            strip.querySelector("button").onclick=()=>{
                strip.hidden=true;
                remember("strip",days);
                suppress();
            };
        }
        if(bar && android && !dismissed("bar")){
            bar.hidden=false;
            bar.querySelector("button").onclick=suppress;
        }
        document.querySelectorAll('a[href^="/lb/app/go/"]').forEach(a=>a.addEventListener("click",suppress));
        if(!dialog || !dialog.showModal || dismissed("popup") || (bar && !bar.hidden)) return;
        dialog.querySelectorAll("button").forEach(b=>b.onclick=()=>dialog.close());
        timer=setTimeout(()=>{
            if(document.hidden || dismissed("popup") || document.querySelector("dialog[open],.modal.show") ||
                document.activeElement?.matches("input,textarea,select,[contenteditable=true]") ||
                document.body.classList.contains("editor_enable")) return;
            dialog.showModal();
            remember("popup",days);
        },Number(root.dataset.delay)*1000);
    }
    if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",init);
    else init();
})();
