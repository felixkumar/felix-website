(() => {
    "use strict";
    function start(){
        const root = document.getElementById("lb-buddy");
        if (!root || root.dataset.ready) return;
        root.dataset.ready = "1";
        const find = selector => root.querySelector(selector);
        const panel = find("#lba-panel"), launch = find(".lba-launch");
        const feed = find(".lba-feed"), form = find(".lba-form");
        const input = form.querySelector("input"), opt = find(".lba-opt input");
        const submit = form.querySelector("button");
        let pending;
        function node(tag, name, text){
            const element = document.createElement(tag);
            element.className = name;
            if (text) element.textContent = text;
            return element;
        }
        function show(open){
            panel.hidden = !open;
            launch.hidden = open;
            launch.setAttribute("aria-expanded", String(open));
            if (!open && opt) opt.checked = false;
            (open ? input : launch).focus({preventScroll:true});
        }
        function bubble(name, text){
            const element = node("div",name,text);
            feed.append(element);
            while (feed.children.length > 21) feed.children[1].remove();
            feed.scrollTop = feed.scrollHeight;
            return element;
        }
        function card(item){
            if (!/^\/shop\//.test(item.url) || !/^\/web\/image\//.test(item.image)) return;
            const link = node("a","lba-product");
            link.href = item.url;
            const img = node("img","");
            img.src = item.image;
            img.alt = "";
            const copy = node("span","");
            copy.append(node("strong","",item.name),node("small","",item.pack || (item.options ? "Choose options" : "View product")));
            link.append(img,copy,node("b","",item.price));
            return link;
        }
        function busy(value){
            input.disabled = submit.disabled = value;
            if (opt) opt.disabled = value;
            form.setAttribute("aria-busy",String(value));
        }
        async function ask(message){
            const text = message.trim();
            if (pending || text.length < 2 || text.length > 180) return;
            const params = {message:text,use_ai:Boolean(opt?.checked)};
            console.log("AI Checkbox Found:", Boolean(opt));
            console.log("AI Enabled:", params.use_ai);
            console.log("CSRF Token Available:", Boolean(opt?.dataset.token));
            if (params.use_ai) params.token = opt.dataset.token;
            if (opt) opt.checked = false;
            const controller = new AbortController();
            pending = controller;
            busy(true);
            input.value = "";
            bubble("lba-user",text);
            const reply = bubble("lba-answer","Checking the shop…");
            const timeout = setTimeout(()=>controller.abort(),20000);
            try{
                const response = await fetch("/lb/assistant/ask",{
                    method:"POST",credentials:"same-origin",signal:controller.signal,
                    headers:{"Content-Type":"application/json"},
                    body:JSON.stringify({jsonrpc:"2.0",method:"call",id:Date.now(),params}),
                });
                if (!response.ok) throw new Error();
                const {result,error} = await response.json();
                if (error || !Array.isArray(result?.products)) throw new Error();
                if (pending !== controller) return;
                reply.replaceChildren(node("small","lba-mode",result.mode),node("p","",result.message));
                for (const item of result.products) {
                    const product = card(item);
                    if (product) reply.append(product);
                }
                feed.scrollTop = Math.max(0, reply.offsetTop - 55);
            }catch{
                reply.textContent = "The shop did not respond. Please try again or use Browse shop.";
            }finally{
                clearTimeout(timeout);
                if (pending === controller) { pending = null; busy(false); }
            }
        }
        launch.addEventListener("click",()=>show(true));
        find(".lba-close").addEventListener("click",()=>show(false));
        root.addEventListener("keydown",e=>{if(e.key==="Escape" && !panel.hidden) show(false);});
        form.addEventListener("submit",e=>{e.preventDefault();ask(input.value);});
        find(".lba-chips").addEventListener("click",e=>{if(e.target.matches("button")) ask(e.target.textContent);});
        find(".lba-clear").addEventListener("click",()=>{
            pending?.abort();pending=null;busy(false);
            if(opt) opt.checked=false;
            feed.replaceChildren(find(".lba-intro"));input.value="";input.focus();
        });
    }
    if (document.readyState==="loading") document.addEventListener("DOMContentLoaded",start);
    else start();
})();
