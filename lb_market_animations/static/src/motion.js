(() => {
    "use strict";
    function start() {
        const root = document.querySelector("#wrap.lb-market");
        const options = document.querySelector("#lb-motion-options");
        if (!root || !options || root.dataset.lbMotion || document.body.classList.contains("editor_enable")) return;
        const off = new Set((options.dataset.stop || "").split(" "));
        if (off.has("all")) return;
        root.dataset.lbMotion = "1";
        const reduce = matchMedia("(prefers-reduced-motion: reduce)");
        const $ = sel => root.querySelector(sel);
        const make = (tag, cls, text) => {
            const node = document.createElement(tag);
            if (cls) node.className = cls;
            if (text) node.textContent = text;
            return node;
        };
        const animate = (element, frames, duration) => {
            if (element && element.animate && !reduce.matches) {
                return element.animate(frames, {duration, easing:"ease-out"});
            }
        };
        const original = $(".lb-hero");
        if (original && !off.has("slides")) {
            const deck = make("div", "lb-motion-deck");
            deck.setAttribute("role", "region");
            deck.setAttribute("aria-label", "Store highlights");
            original.before(deck);
            deck.append(original);
            const slides = [original];
            function add(tag, title, accent, text, cta, href, src, theme) {
                const panel = make("section", "lb-hero lb-motion-panel " + theme);
                const img = make("img");
                img.alt = "";
                img.src = src;
                const body = make("div");
                const heading = make("h2", "lb-motion-heading", title);
                heading.append(make("br"), make("em", "", accent));
                const link = make("a", "lb-action", cta + " ↗");
                link.href = href;
                body.append(make("small", "", tag), heading, make("p", "", text), link);
                panel.append(img, body);
                deck.append(panel);
                slides.push(panel);
            }
            const meal = $("#lb-breakfast .lb-am-photo img");
            if (meal) add("LB MART / BREAKFAST", "Healthy", "Morning", "Discover the breakfast menu for your morning routine.", "View menu", "#lb-breakfast", meal.src, "lb-motion-meal");
            const offer = $(".lb-card .lb-buy del");
            if (offer) {
                const card = offer.closest(".lb-card");
                const image = card.querySelector("img");
                const link = card.querySelector("a:not(.lb-heart)");
                if (image && link) add("IN THE SPOTLIGHT", "Special", "price", card.querySelector("strong").textContent.trim().slice(0, 60), "View product", link.href, image.src, "lb-motion-meal");
            }
            const play = $(".lb-play a, .lb-play-link");
            if (play) add("LB FRESH BASKET / DENKANIKOTTAI", "Groceries in", "your pocket.", "Shop LB Mart on your phone with our Android app.", "Get on Google Play", play.href, "/lb_fresh_market/static/src/basket.webp", "lb-motion-meal");
            add("THE TEA SHELF", "Take a", "chai break.", "Pick your favourite tea for the afternoon.", "Shop tea", "/shop?search=tea", "/lb_fresh_market/static/src/chai.webp", "lb-motion-chai");
            let index = 0, paused = off.has("autoplay") || reduce.matches, hover = false, visible = true;
            const controls = make("div", "lb-motion-controls");
            deck.append(controls);
            function button(label, text, action) {
                const b = make("button", "", text);
                b.type = "button";
                b.setAttribute("aria-label", label);
                b.addEventListener("click", action);
                controls.append(b);
                return b;
            }
            const status = make("span");
            const toggle = button("Pause slides", "Ⅱ", () => { paused = !paused; refresh(); });
            toggle.hidden = off.has("autoplay");
            button("Previous slide", "←", () => show(index - 1));
            controls.append(status);
            button("Next slide", "→", () => show(index + 1));
            let timer;
            function refresh() {
                clearTimeout(timer);
                toggle.textContent = paused ? "▶" : "Ⅱ";
                toggle.setAttribute("aria-label", paused ? "Play slides" : "Pause slides");
                if (!paused && !hover && visible && !document.hidden && deck.isConnected) {
                    timer = setTimeout(() => show(index + 1), 5000);
                }
            }
            function show(n) {
                index = (n + slides.length) % slides.length;
                slides.forEach((el, i) => {
                    el.classList.toggle("lb-motion-away", i !== index);
                    el.setAttribute("aria-hidden", String(i !== index));
                    el.inert = i !== index;
                });
                status.textContent = (index + 1) + " / " + slides.length;
                refresh();
            }
            deck.addEventListener("mouseenter", () => { hover = true; refresh(); });
            deck.addEventListener("mouseleave", () => { hover = false; refresh(); });
            deck.addEventListener("focusin", e => {
                if (e.target !== toggle) { paused = true; refresh(); }
            });
            reduce.addEventListener("change", () => { if (reduce.matches) paused = true; refresh(); });
            document.addEventListener("visibilitychange", refresh);
            if ("IntersectionObserver" in window) {
                new IntersectionObserver(entries => {visible = entries[0].isIntersecting; refresh();}).observe(deck);
            }
            show(0);
        }
        const search = $('.lb-tools input[type="search"]');
        if (search && !off.has("search")) {
            const hints = ["rice and pulses", "milk and bread", "tea and biscuits", "fruit and vegetables", "breakfast essentials"];
            let n = 0;
            const timer = setInterval(() => {
                if (!search.isConnected) return clearInterval(timer);
                if (reduce.matches || document.hidden || search.value || search === document.activeElement) return;
                search.placeholder = "Search for " + hints[n++ % hints.length] + "…";
                animate(search, [{opacity:.63},{opacity:1}], 320);
            }, 3000);
        }
        if (!off.has("hover")) root.classList.add("lb-motion-hover");
        if (!off.has("steam")) {
            const tea = $(".lb-tea");
            if (tea) {
                const steam = make("span", "lb-motion-steam");
                steam.setAttribute("aria-hidden","true");
                steam.append(make("i"), make("i"), make("i"));
                tea.append(steam);
            }
        }
        const pop = el => animate(el, [{transform:"scale(1)"},{transform:"scale(1.19)"},{transform:"scale(1)"}], 370);
        const basket = $(".lb-tools .lb-action");
        function fly(box) {
            if (!basket || reduce.matches) return;
            const image = box.closest(".lb-card")?.querySelector("img, .lb-art");
            if (!image) return pop(basket);
            const a = image.getBoundingClientRect(), b = basket.getBoundingClientRect();
            const x = a.left + a.width/2 - 22, y = Math.max(22, a.top + a.height/2 - 22);
            const dx = b.left + b.width/2 - x - 22, dy = Math.max(12, b.top + b.height/2 - 22) - y;
            const copy = image.cloneNode(false);
            copy.removeAttribute("id");
            copy.setAttribute("aria-hidden", "true");
            copy.classList.add("lb-motion-flight");
            copy.style.left = x + "px";
            copy.style.top = y + "px";
            root.append(copy);
            const flight = animate(copy, [
                {transform:"scale(1)",opacity:1},
                {transform:"translate("+dx*.45+"px,"+(dy*.6-42)+"px) scale(.82)",opacity:.95},
                {transform:"translate("+dx+"px,"+dy+"px) scale(.25)",opacity:0}
            ], 540);
            if (flight) flight.finished.then(() => {copy.remove(); pop(basket);}, () => copy.remove());
            else copy.remove();
        }
        new MutationObserver(changes => {
            for (const {target, attributeName, oldValue} of changes) {
                if (reduce.matches) continue;
                if (!off.has("cart") && attributeName === "data-qty" && target.matches(".lb-basket-control") && Number(target.dataset.qty) > Number(oldValue)) fly(target);
                if (!off.has("heart") && attributeName === "aria-pressed" && target.matches(".lb-heart") && target.dataset.pending === "1" && oldValue === "false" && target.getAttribute("aria-pressed") === "true") pop(target);
            }
        }).observe(root, {subtree:true,attributes:true,attributeOldValue:true,attributeFilter:["data-qty","aria-pressed"]});
    }
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
    else start();
})();
