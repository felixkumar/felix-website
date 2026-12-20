(() => {
    "use strict";
    function start() {
        const root = document.querySelector("#wrap.lb-market");
        if (!root || root.dataset.lbFeedback) return;
        root.dataset.lbFeedback = "1";
        const reduced = matchMedia("(prefers-reduced-motion: reduce)");
        const panel = document.createElement("aside");
        panel.className = "lbf-confirm";
        panel.setAttribute("aria-label","Basket update");
        panel.hidden = true;
        panel.innerHTML = '<span class="lbf-check" aria-hidden="true">✓</span><div role="status" aria-atomic="true"><strong></strong><span></span></div><a href="/shop/cart">View basket →</a><button type="button" aria-label="Close basket update">×</button>';
        document.body.append(panel);
        const title = panel.querySelector("strong");
        const subtitle = panel.querySelector("div span");
        let timer, origin, hovered = false;
        function close() {
            clearTimeout(timer);
            if (panel.contains(document.activeElement) && origin?.isConnected) {
                origin.querySelector("button:not([hidden]):not(:disabled):not(.lb-counter[hidden] button)")?.focus({preventScroll:true});
            }
            panel.hidden = true;
            hovered = false;
        }
        function schedule(){
            clearTimeout(timer);
            if (!hovered && !panel.contains(document.activeElement)) timer = setTimeout(close, 4200);
        }
        panel.querySelector("button").addEventListener("click",close);
        panel.addEventListener("mouseenter",()=>{hovered=true;clearTimeout(timer);});
        panel.addEventListener("mouseleave",()=>{hovered=false;schedule();});
        panel.addEventListener("focusin",()=>clearTimeout(timer));
        panel.addEventListener("focusout",()=>setTimeout(schedule,0));
        document.addEventListener("keydown",e=>{if(e.key==="Escape" && !panel.hidden) close();});
        window.addEventListener("pagehide",close);
        function animate(node,frames,options) {
            if (node?.animate && !reduced.matches) node.animate(frames, options);
        }
        function confirmChange(box, previous) {
            const qty = Number(box.dataset.qty);
            if (previous === null || !Number.isFinite(qty) || qty < 0 || qty === Number(previous)) return;
            origin = box;
            const card = box.closest("article");
            const name = card?.querySelector("a strong, h3")?.textContent.trim() || "Product";
            const pack = card?.querySelector(".lb-pack")?.textContent.trim();
            const action = qty===0 ? "Removed from basket" : Number(previous)===0 ? "Added to basket" : "Quantity updated";
            title.textContent = name;
            subtitle.textContent = [action, qty ? "Qty " + qty : "", pack || ""].filter(Boolean).join(" · ");
            const bar = document.querySelector(".lap-sticky:not([hidden])");
            panel.style.setProperty("--lbf-offset", bar?.offsetHeight ? bar.offsetHeight+14+"px" : "0px");
            const first = panel.hidden;
            panel.hidden = false;
            if (first) animate(panel,[{opacity:0,transform:"translateY(12px)"},{opacity:1,transform:"translateY(0)"}],{duration:230,easing:"ease-out"});
            animate(panel.firstElementChild,[{transform:"scale(.75)"},{transform:"scale(1.1)"},{transform:"scale(1)"}],{duration:300});
            animate(box.querySelector(qty ? "output" : ".lb-add"),[{transform:"scale(.92)"},{transform:"scale(1.06)"},{transform:"scale(1)"}],{duration:260});
            schedule();
        }
        new MutationObserver(records=>{
            for (const r of records) {
                if (r.target.matches(".lb-basket-control")) confirmChange(r.target,r.oldValue);
            }
        }).observe(root,{attributes:true,attributeFilter:["data-qty"],attributeOldValue:true,subtree:true});
        let frame;
        root.addEventListener("click",e=>{
            const btn = e.target.closest(".lbp-bar button[data-kind]");
            if (!btn || reduced.matches) return;
            const grid = btn.closest(".lbp")?.querySelector(".lbp-grid");
            if (!grid) return;
            cancelAnimationFrame(frame);
            frame=requestAnimationFrame(()=>{
                const bounds=grid.getBoundingClientRect();
                let index=0;
                for(const card of grid.querySelectorAll("article:not([hidden])")){
                    const rect=card.getBoundingClientRect();
                    if(rect.left>=bounds.right || rect.right<=bounds.left || rect.top>=innerHeight || rect.bottom<=0) continue;
                    animate(card,[{opacity:.65,transform:"translateY(5px)"},{opacity:1,transform:"translateY(0)"}],
                        {duration:180,delay:Math.min(index++,8)*14,easing:"ease-out",fill:"backwards"});
                }
            });
        });
    }
    if (document.readyState==="loading") document.addEventListener("DOMContentLoaded",start);
    else start();
})();
