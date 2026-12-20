(() => {
    "use strict";
    function init(){
        const banner=document.querySelector("#wrap .lap-banner");
        const qr=banner?.querySelector("figure img");
        if(!qr || !banner.querySelector(".lap-copy a") || document.getElementById("lb-corner") ||
           document.body.classList.contains("editor_enable") || !matchMedia("(min-width: 1024px)").matches ||
           matchMedia("(display-mode: standalone), (display-mode: fullscreen)").matches)return;
        const key="lb-corner:"+location.hostname;
        try{if(Number(localStorage.getItem(key))>Date.now())return;}catch{}
        const card=document.createElement("aside");
        card.id="lb-corner";
        card.hidden=true;
        card.setAttribute("aria-label","LB Fresh Basket Android app");
        card.innerHTML='<div id="lb-corner-panel" hidden><p>Scan with your Android phone</p><a target="_blank" rel="noopener noreferrer">Open Google Play</a></div><div class="lb-corner-row"><button type="button" aria-expanded="false" aria-controls="lb-corner-panel"><b>LB</b><span>LB Fresh Basket<small>Get the app ↑</small></span></button><button type="button" aria-label="Dismiss for 7 days">×</button></div>';
        const panel=card.firstElementChild, toggle=card.querySelector("button"), close=card.querySelector("button:last-child");
        const image=qr.cloneNode(false);
        image.removeAttribute("id");
        image.alt="Scan for LB Fresh Basket on Google Play";
        panel.prepend(image);
        panel.querySelector("a").href=banner.querySelector(".lap-copy a").href;
        function expand(open){
            panel.hidden=!open;
            toggle.setAttribute("aria-expanded",String(open));
            toggle.querySelector("small").textContent=open?"Hide QR code ↓":"Get the app ↑";
        }
        toggle.onclick=()=>expand(panel.hidden);
        const events=new AbortController();
        const watch=new IntersectionObserver(([e])=>{
            card.hidden=e.isIntersecting;
            if(card.hidden)expand(false);
        });
        function dismiss(){
            try{localStorage.setItem(key,String(Date.now()+604800000));}catch{}
            watch.disconnect();events.abort();card.remove();
        }
        close.onclick=dismiss;
        document.addEventListener("keydown",e=>{
            if(e.key==="Escape" && !panel.hidden){expand(false);toggle.focus({preventScroll:true});}
        },{signal:events.signal});
        document.addEventListener("click",e=>{
            if(!card.contains(e.target))expand(false);
        },{signal:events.signal});
        document.querySelector(".lap-strip button")?.addEventListener("click",dismiss,{signal:events.signal});
        document.body.append(card);
        setTimeout(()=>{
            if(card.isConnected && banner.getClientRects().length) watch.observe(banner);
        },3000);
    }
    if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);
    else init();
})();
