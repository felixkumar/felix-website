(() => {
    "use strict";
    function start(){
        const dialog=document.getElementById("lbsc");
        if(!dialog?.showModal || dialog.dataset.ready) return;
        dialog.dataset.ready="1";
        const find=s=>dialog.querySelector(s);
        const items=find(".lbsc-items"), status=find(".lbsc-status"), picks=find(".lbsc-picks");
        const totals=find(".lbsc-totals"), pay=find(".lbsc-pay"), goal=find(".lbsc-goal");
        let running=false, pending=false;
        function el(tag,text,cls){
            const node=document.createElement(tag);
            if(text!=null)node.textContent=text;
            if(cls)node.className=cls;
            return node;
        }
        function image(src){
            const img=el("img");img.alt="";img.src=src;img.loading="lazy";return img;
        }
        async function rpc(path,params){
            const controller=new AbortController();
            const timer=setTimeout(()=>controller.abort(),12000);
            try{
                const response=await fetch(path,{method:"POST",credentials:"same-origin",
                    headers:{"Content-Type":"application/json"},signal:controller.signal,
                    body:JSON.stringify({jsonrpc:"2.0",method:"call",id:Date.now(),params})});
                if(!response.ok)throw Error();
                const data=await response.json();
                if(data.error || !data.result)throw Error();
                return data.result;
            }finally{clearTimeout(timer);}
        }
        function sync(data){
            document.querySelectorAll(".lb-count").forEach(n=>n.textContent=data.count);
            try{sessionStorage.setItem("website_sale_cart_quantity",data.count);}catch{}
            document.querySelectorAll(".lb-basket-control[data-product]").forEach(box=>{
                if(box.getAttribute("aria-busy")==="true")return;
                const matches=data.lines.filter(l=>l.pid===Number(box.dataset.product));
                if(matches.length>1 || (matches.length && !matches[0].editable))return;
                const qty=matches[0]?.qty||0;
                box.dataset.line=String(matches[0]?.id||0);
                box.dataset.qty=String(qty);
                const counter=box.querySelector(".lb-counter"), add=box.querySelector(".lb-add");
                if(counter && add){
                    add.hidden=qty>0;counter.hidden=!qty;
                    counter.querySelector("output").textContent=qty;
                }
                const msg=box.querySelector(".lb-message");
                if(msg && /^(In basket ·|Removed from basket)/.test(msg.textContent))msg.textContent="";
            });
        }
        function render(data,warning){
            const focus=document.activeElement?.dataset?.key;
            items.replaceChildren();picks.replaceChildren();totals.replaceChildren();
            goal.hidden=!data.goal;
            if(data.goal){
                const g=data.goal;
                goal.querySelector("strong").textContent=g.remaining ?
                    g.remaining+" to the free delivery threshold" : "Delivery threshold reached";
                goal.querySelector("progress").value=g.percent;
                goal.querySelector("small").textContent=[g.basis+" of "+g.amount,g.note,"Eligibility confirmed at checkout."].filter(Boolean).join(" · ");
            }
            status.textContent=warning || (data.lines.length?"":"Your basket is empty.");
            pay.hidden=!data.lines.length;
            for(const line of data.lines){
                const row=el("div",null,"lbsc-row"), body=el("div"), q=el("div",null,"lbsc-qty");
                body.append(el("strong",line.name));
                if(line.editable){
                    for(const delta of [-1,1]){
                        const btn=el("button",delta===1?"+":"−");
                        btn.type="button";btn.dataset.key=line.id+"_"+delta;
                        btn.setAttribute("aria-label",(delta===1?"Increase ":"Decrease ")+line.name);
                        btn.onclick=()=>load({product_id:line.pid,line_id:line.id,set_qty:Math.max(0,line.qty+delta),display:false});
                        q.append(btn);
                        if(delta===-1)q.append(el("span",line.qty));
                    }
                }else q.append(el("small","Qty "+line.qty+" · Edit in full basket"));
                body.append(q);row.append(image(line.image),body,el("b",line.amount));items.append(row);
            }
            if(data.lines.length){
                for(const [label,value] of [["Items incl. tax",data.subtotal],["Delivery",data.delivery||"At checkout"],["Current order total",data.total]]){
                    const line=el("div");line.append(el("span",label),el("b",value));totals.append(line);
                }
                totals.append(el("small","Final charges depend on your address and delivery method."));
            }
            if(data.suggestions?.length){
                picks.append(el("h3","You may also like"));
                for(const product of data.suggestions){
                    if(!/^\/shop\//.test(product.url))continue;
                    const a=el("a");a.href=product.url;a.append(image(product.image),el("span",product.name),el("b","↗"));picks.append(a);
                }
            }
            sync(data);
            if(focus && dialog.open)(Array.from(items.querySelectorAll("button")).find(b=>b.dataset.key===focus)||find("[data-close]")).focus({preventScroll:true});
        }
        async function load(change){
            if(running){if(!change)pending=true;return;}
            running=true;
            dialog.setAttribute("aria-busy","true");
            status.textContent=change?"Updating basket…":"Checking basket…";
            pay.hidden=true;
            try{
                let warning="";
                if(change){
                    const result=await rpc("/shop/cart/update_json",change);
                    const msg=result.warning || result.notification_info?.warning;
                    if(typeof msg==="string")warning=msg;
                }
                const data=await rpc("/lb/smart-cart/state",{});
                if(!Array.isArray(data.lines))throw Error();
                if(change && !warning && (data.lines.find(l=>l.id===change.line_id)?.qty||0)!==change.set_qty)
                    warning="Quantity adjusted. Check availability in the full basket.";
                render(data,warning);
            }catch{
                status.textContent="Could not confirm the basket. Open Full basket to check before retrying.";
                items.replaceChildren();picks.replaceChildren();totals.replaceChildren();goal.hidden=pay.hidden=true;
            }finally{
                running=false;dialog.removeAttribute("aria-busy");
                if(pending){pending=false;load();}
            }
        }
        function open(){
            if(!dialog.open){dialog.showModal();find(".lbsc-main").scrollTop=0;}
            load();
        }
        document.addEventListener("click",e=>{
            const link=e.target.closest('.lb-tools a[href="/shop/cart"],.lbf-confirm a[href="/shop/cart"]');
            if(!link || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || document.body.classList.contains("editor_enable"))return;
            e.preventDefault();open();
        });
        dialog.addEventListener("click",e=>{
            if(e.target.closest("[data-close]") || (e.target===dialog && e.clientX<dialog.getBoundingClientRect().left))dialog.close();
        });
        const root=document.querySelector("#wrap");
        if(root)new MutationObserver(records=>{
            if(!records.some(r=>r.target.matches(".lb-basket-control") && r.target.getAttribute("aria-busy")==="true" && Number(r.target.dataset.qty)>Number(r.oldValue)))return;
            if(dialog.open || (dialog.dataset.manual!=="1" && !document.querySelector("dialog[open],.modal.show")))open();
        }).observe(root,{subtree:true,attributes:true,attributeFilter:["data-qty"],attributeOldValue:true});
    }
    if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start);else start();
})();
