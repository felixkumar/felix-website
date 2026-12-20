(() => {
    "use strict";
    function start(){
        if(!document.getElementById("lbao-mode"))return;
        const destination="/market/order-app";
        const main=document.querySelector("#wrap");
        if(main && !main.querySelector(".lbao-panel") && main.querySelector(".lb-tools, .oe_website_sale, #products_grid, #product_detail")){
            const note=document.createElement("div");
            note.className="lbao-note";
            note.textContent="Browse here. Orders are available only in the Android app. ";
            const link=document.createElement("a");
            link.href=destination;link.textContent="Get the app →";
            note.append(link);
            const nav=main.querySelector(".lb-links");
            if(nav)nav.after(note);else main.prepend(note);
        }
        const buy=".lb-basket-control, #add_to_cart, #buy_now, .o_we_buy_now, .js_add_cart_json, .a-submit.js_check_product, .o_wsale_product_btn .a-submit, .o_wsale_product_btn .js_add_cart_json, .o_wsale_product_btn .o_add_cart, .o_wish_add_to_cart, .o_wsale_product_information .js_add_cart_json";
        function button(){
            const link=document.createElement("a");
            link.className="lbao-order";
            link.href=destination;link.textContent="Order in app";
            return link;
        }
        function update(){
            document.querySelectorAll(buy).forEach(el=>{
                if(el.closest("#lbsc") || el.dataset.lbao)return;
                el.dataset.lbao="1";el.hidden=true;
                if(el.matches(".js_add_cart_json") && el.closest(".css_quantity"))return;
                el.after(button());
            });
            document.querySelectorAll('a[href*="/shop/cart"],a[href*="/shop/checkout"],.lb-am-buy a,.lbr-buy a').forEach(a=>{
                const url=new URL(a.href,location.href);
                if(a.origin!==location.origin || (!a.matches(".lb-am-buy a,.lbr-buy a") && !/\/shop\/(cart|checkout)(\/|$)/.test(url.pathname)))return;
                a.href=destination;
                if(!a.dataset.lbao){
                    a.dataset.lbao="1";a.textContent="Order in app";a.setAttribute("aria-label","Order in the LB Fresh Basket app");
                }
            });
            const help=document.querySelector(".lb-help");
            if(help && !help.dataset.lbao){
                help.dataset.lbao="1";
                help.querySelectorAll("details").forEach(item=>{
                    if(/quantities|delivery charges/i.test(item.querySelector("summary")?.textContent||""))item.hidden=true;
                });
            }
            const list=document.querySelector("#lbph-results .lb-title + p");
            if(list)list.textContent="Check products here and place your order in the Android app.";
        }
        update();
        document.addEventListener("submit",e=>{
            const url=new URL(e.target.action||location.href,location.href);
            if(/\/shop\/(cart|checkout)(\/|$)/.test(url.pathname)){
                e.preventDefault();e.stopImmediatePropagation();location.assign(destination);
            }
        },true);
        let frame;
        new MutationObserver(records=>{
            if(records.some(r=>Array.from(r.addedNodes).some(n=>n.nodeType===1&&!n.matches(".lbao-order")))){
                cancelAnimationFrame(frame);frame=requestAnimationFrame(update);
            }
        }).observe(document.body,{subtree:true,childList:true});
    }
    if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start);else start();
})();
