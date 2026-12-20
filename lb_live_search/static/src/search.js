(() => {
    "use strict";
    let serial = 0;
    function bind(input) {
        const form = input.form;
        if (!form || form.dataset.lbLive) return;
        form.dataset.lbLive = "1";
        input.placeholder = "Search groceries · மளிகை தேடல்";
        input.setAttribute("aria-label", "Search groceries · மளிகை தேடல்");
        const panel = document.createElement("div");
        panel.className = "lb-live-panel";
        panel.id = "lb-live-" + (++serial);
        panel.hidden = true;
        panel.setAttribute("role", "listbox");
        panel.setAttribute("aria-label", "Grocery suggestions");
        const status = document.createElement("span");
        status.className = "lb-live-sr";
        status.setAttribute("role", "status");
        form.append(panel, status);
        for (const [key, value] of Object.entries({
            autocomplete:"off", role:"combobox", "aria-autocomplete":"list",
            "aria-controls":panel.id, "aria-expanded":"false",
        })) input.setAttribute(key, value);

        let timer, active = -1, generation = 0, pending, options = [], composing = false;
        function cancel() {
            generation++;
            clearTimeout(timer);
            if (pending) pending.abort();
            pending = null;
        }
        function reset() {
            active = -1;
            options = [];
            input.removeAttribute("aria-activedescendant");
            panel.replaceChildren();
        }
        function close() {
            cancel();
            reset();
            panel.hidden = true;
            input.setAttribute("aria-expanded", "false");
            status.textContent = "";
        }
        function node(tag, cls, text) {
            const el = document.createElement(tag);
            el.className = cls;
            if (text) el.textContent = text;
            return el;
        }
        function row(item, kind) {
            if (typeof item.url !== "string" || !/^\/shop(?:\/|\?|$)/.test(item.url)) return;
            const a = node("a", "lb-live-row lb-live-" + kind);
            a.href = item.url;
            a.id = panel.id + "-" + options.length;
            a.tabIndex = -1;
            a.setAttribute("role", "option");
            a.setAttribute("aria-selected", "false");
            if (kind === "product") {
                const img = node("img", "lb-live-img");
                img.alt = "";
                img.src = item.image;
                a.append(img);
            }
            const label = node("span", "lb-live-name");
            label.append(node("strong", "", item.name));
            if (item.pack || item.options) label.append(node("small", "",
                [item.pack, item.options ? "Choose options" : ""].filter(Boolean).join(" · ")));
            a.append(label, node("b", "lb-live-price", item.price || "→"));
            panel.append(a);
            options.push(a);
        }
        function render(query, data, error) {
            reset();
            const count = data.products.length + data.categories.length;
            if (!count) panel.append(node("div","lb-live-note", error ?
                "Suggestions unavailable. Press Enter to search the shop." :
                "Try another name · வேறு பெயரைத் தேடவும்"));
            for (const [key, title, kind] of [["categories","Departments","category"],["products","Products","product"]]) {
                if (!data[key].length) continue;
                panel.append(node("div","lb-live-title",title));
                data[key].forEach(item => row(item,kind));
            }
            row({name:"Search shop for “" + query + "”", url:"/shop?search=" + encodeURIComponent(query)}, "all");
            panel.hidden = false;
            status.textContent = error ? "Suggestions unavailable" : count + " suggestions";
            input.setAttribute("aria-expanded","true");
            panel.scrollTop = 0;
        }
        async function lookup(query, token) {
            const controller = new AbortController();
            pending = controller;
            const timeout = setTimeout(() => controller.abort(), 7000);
            try {
                const response = await fetch("/lb/live-search/suggest", {
                    method:"POST", credentials:"same-origin", signal:controller.signal,
                    headers:{"Content-Type":"application/json"},
                    body:JSON.stringify({jsonrpc:"2.0",method:"call",params:{query},id:token}),
                });
                if (!response.ok) throw new Error("Search unavailable");
                const {result, error} = await response.json();
                if (error || !Array.isArray(result?.products) || !Array.isArray(result.categories))
                    throw new Error("Unexpected search response");
                if (generation === token) render(query, result, false);
            } catch {
                if (generation === token) render(query, {products:[],categories:[]}, true);
            } finally {
                clearTimeout(timeout);
                if (pending === controller) pending = null;
            }
        }
        function schedule() {
            close();
            const query = input.value.trim();
            if (composing || query.length < 2 || query.length > 80) return;
            const token = generation;
            timer = setTimeout(() => lookup(query, token), 260);
        }
        input.addEventListener("compositionstart", () => {composing=true; close();});
        input.addEventListener("compositionend", () => {composing=false; schedule();});
        input.addEventListener("input", schedule);
        input.addEventListener("focus", schedule);
        input.addEventListener("keydown", e => {
            if (e.isComposing || composing) return;
            if (e.key === "Escape") {e.preventDefault(); close(); return;}
            if (e.key === "Tab") {close(); return;}
            if (panel.hidden || !options.length) return;
            if (e.key === "Enter" && active >= 0) {
                e.preventDefault();
                options[active].click();
            } else if (e.key === "ArrowDown" || e.key === "ArrowUp") {
                e.preventDefault();
                const step = e.key === "ArrowDown" ? 1 : -1;
                if (active < 0 && step < 0) active = 0;
                active = (active + step + options.length) % options.length;
                options.forEach((el,i) => el.setAttribute("aria-selected", String(i === active)));
                input.setAttribute("aria-activedescendant", options[active].id);
                options[active].scrollIntoView({block:"nearest"});
            }
        });
        form.addEventListener("submit", close);
        document.addEventListener("pointerdown", e => {if (!form.contains(e.target)) close();});
        document.addEventListener("focusin", e => {if (!form.contains(e.target)) close();});
        window.addEventListener("pagehide", close);
    }
    function init() {
        document.querySelectorAll('.lb-tools form[role="search"] input[name="search"]').forEach(bind);
    }
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
    else init();
})();
