(() => {
    "use strict";
    function start(){
        if(document.getElementById("lbz-modal") || document.body.classList.contains("editor_enable") || !window.HTMLDialogElement)return;
        const cards=document.querySelectorAll("#lb-produce .lbp-grid article,.lb-market .lb-shelf article.lb-card");
        if(!cards.length)return;
        const pop=document.createElement("div"), modal=document.createElement("dialog");
        pop.id="lbz-pop";pop.hidden=true;pop.setAttribute("aria-hidden","true");
        modal.id="lbz-modal";modal.setAttribute("aria-labelledby","lbz-title");
        for(const node of [pop,modal]){
            node.innerHTML='<div class="lbz-media"></div><div class="lbz-label"><strong></strong><span></span></div>';
            document.body.append(node);
        }
        modal.querySelector("strong").id="lbz-title";
        const close=document.createElement("button");
        close.type="button";close.textContent="×";close.setAttribute("aria-label","Close product photo");
        modal.append(close);
        close.onclick=()=>modal.close();
        modal.onclick=e=>{
            const r=modal.getBoundingClientRect();
            if(e.target===modal && (e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom))modal.close();
        };
        modal.addEventListener("close",()=>modal.querySelector(".lbz-media").replaceChildren());
        let timer;
        function hide(){clearTimeout(timer);pop.hidden=true;}
        window.addEventListener("scroll",hide,{capture:true,passive:true});
        window.addEventListener("resize",hide);
        window.addEventListener("blur",hide);
        document.addEventListener("keydown",hide);
        document.addEventListener("pointerdown",hide,true);
        for(const card of cards){
            const target=card.querySelector('a img[src*="/web/image/product.template/"],a .sample');
            if(!target)continue;
            const name=card.querySelector("a strong")?.textContent.trim() || "Product";
            const button=document.createElement("button");
            button.type="button";button.className="lbz-open";
            button.setAttribute("aria-label","Enlarge "+name);
            button.setAttribute("aria-haspopup","dialog");
            button.innerHTML='<svg width="18" height="18" viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="M15 15l6 6M7 10h6M10 7v6"/></svg>';
            card.classList.add("lbz-host");target.classList.add("lbz-target");card.append(button);
            function fill(node){
                const media=node.querySelector(".lbz-media");
                media.replaceChildren();media.removeAttribute("style");
                if(target.tagName==="IMG"){
                    const img=new Image();
                    img.alt=name;
                    const thumb=target.currentSrc||target.src;
                    img.onerror=()=>{img.onerror=null;img.src=thumb;};
                    img.src=thumb.replace(/\/image_(128|256|512)(?=[/?#]|$)/,"/image_1024");
                    media.append(img);
                }else{
                    const css=getComputedStyle(target);
                    media.style.backgroundImage=css.backgroundImage;
                    media.style.backgroundPosition=css.backgroundPosition;
                }
                node.querySelector("strong").textContent=name;
                node.querySelector(".lbz-label span").textContent=[".lb-pack",".lb-buy b"].map(sel=>card.querySelector(sel)?.textContent.trim()).filter(Boolean).join(" · ");
            }
            function enter(e){
                if(e.pointerType!=="mouse" || innerWidth<768 || modal.open)return;
                hide();
                timer=setTimeout(()=>{
                    if(!target.isConnected || !target.getClientRects().length || document.querySelector("dialog[open]"))return;
                    fill(pop);pop.hidden=false;
                    const r=card.getBoundingClientRect(),w=pop.offsetWidth,h=pop.offsetHeight;
                    const left=r.right+w+24<=innerWidth?r.right+12:r.left-w-12;
                    if(left<8){hide();return;}
                    pop.style.left=left+"px";
                    pop.style.top=Math.max(8,Math.min(innerHeight-h-8,r.top+(r.height-h)/2))+"px";
                },180);
            }
            function open(e){
                if(e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)return;
                e.preventDefault();hide();fill(modal);modal.showModal();
            }
            for(const el of [button,target]){
                el.addEventListener("pointerenter",enter);
                el.addEventListener("pointerleave",hide);
                el.addEventListener("click",open);
            }
        }
    }
    if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",start);else start();
})();
