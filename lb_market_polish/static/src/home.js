(() => {
    "use strict";
    function init(){
        const root=document.querySelector("#wrap.lb-new");
        const top=root?.querySelector("#lb_market_top");
        if(!top || !root.querySelector("#lb-rail") || root.classList.contains("lbs-home") ||
            document.body.classList.contains("editor_enable"))return;
        root.classList.add("lbs-home");
        const shortcuts=document.createElement("nav");
        shortcuts.className="lbs-choices";
        shortcuts.setAttribute("aria-label","Shop by occasion");
        function add(id,label,title,img){
            if(!root.querySelector(id) || !img)return;
            const a=document.createElement("a");
            a.href=id;
            const photo=new Image();
            photo.alt="";photo.src=img.currentSrc||img.src;
            const tag=document.createElement("small"),text=document.createElement("strong"),icon=document.createElement("span");
            tag.textContent=label;text.textContent=title;icon.textContent="↓";
            icon.setAttribute("aria-hidden","true");
            a.append(photo,tag,text,icon);shortcuts.append(a);
        }
        add("#lb-produce","FRESH PICKS","Fruit & veg",root.querySelector("#lb-produce .lbp-hero img"));
        add("#lb-breakfast","MORNING MENU","Breakfast",root.querySelector("#lb-breakfast .lb-am-photo img"));
        if(shortcuts.children.length===2)top.append(shortcuts);
        const shelf=root.querySelector(".lb-shelf");
        const app=root.querySelector(".lap-banner");
        if(shelf && app && !shelf.contains(app))shelf.after(app);
        const header=root.querySelector(".lb-tools");
        if(header){
            function measure(){root.style.setProperty("--lbs-top",header.offsetHeight+12+"px");}
            if(window.ResizeObserver)new ResizeObserver(measure).observe(header);
            measure();
            const watch=document.createElement("span");
            watch.className="lbs-sentinel";
            header.before(watch);
            if(window.IntersectionObserver)new IntersectionObserver(([entry])=>{
                header.classList.toggle("lbs-stuck",entry.boundingClientRect.top<0);
            }).observe(watch);
        }
    }
    if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);
    else init();
})();
