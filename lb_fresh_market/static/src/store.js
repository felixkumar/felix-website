(() => {
    "use strict";
    document.addEventListener("input", (event) => {
        if (!event.target.matches(".lb-filter")) return;
        const term = event.target.value.trim().toLocaleLowerCase();
        let count = 0;
        for (const entry of document.querySelectorAll("#lb-directory a")) {
            entry.hidden = !entry.textContent.toLocaleLowerCase().includes(term);
            if (!entry.hidden) count++;
        }
        document.getElementById("lb-empty").hidden = count > 0;
    });
})();
document.addEventListener("click", (event) => {
    const button = event.target.closest(".lb-title button[data-slide]");
    const rail = document.getElementById("lb-rail");
    if (!button || !rail) return;
    const direction = Number(button.dataset.slide);
    const max = rail.scrollWidth - rail.clientWidth;
    const left = direction > 0 && rail.scrollLeft >= max - 2 ? 0 :
        direction < 0 && rail.scrollLeft <= 2 ? max :
        rail.scrollLeft + direction * rail.clientWidth * 0.8;
    rail.scrollTo({left, behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth"});
});

(() => {
    "use strict";
    // Serialize changes across cards, including creation of the first guest cart.
    let queue = Promise.resolve();
    async function update(box, delta) {
        const message = box.querySelector(".lb-message");
        const counter = box.querySelector(".lb-counter");
        const add = box.querySelector(".lb-add");
        const old = Number(box.dataset.qty);
        const line = Number(box.dataset.line);
        const params = {
            product_id: Number(box.dataset.product),
            display: false,
            force_create: true,
        };
        if (line) params.line_id = line;
        if (delta > 0) params.add_qty = 1;
        else if (line && old > 0) params.set_qty = Math.max(0, old - 1);
        else return;
        try {
            const response = await fetch("/shop/cart/update_json", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                credentials: "same-origin",
                body: JSON.stringify({jsonrpc: "2.0", method: "call", id: Date.now(), params}),
            });
            if (!response.ok) throw new Error("Cart request failed");
            const data = await response.json();
            const result = data.result;
            if (data.error || !result) throw new Error("Cart response missing");
            const warning = result.warning || result.notification_info?.warning;
            if (typeof result.quantity !== "number") {
                if (typeof warning === "string" && warning) {
                    message.textContent = warning;
                    return;
                }
                throw new Error("Quantity unavailable");
            }
            const qty = result.quantity;
            const total = result.cart_quantity ?? (qty === 0 && old > 0 && !warning ? 0 : null);
            if (qty < 0 || (qty && !(result.line_id || line))) throw new Error("Invalid line");
            box.dataset.qty = String(qty);
            box.dataset.line = String(qty ? (result.line_id || line) : 0);
            add.hidden = qty > 0;
            counter.hidden = !qty;
            counter.querySelector("output").textContent = String(qty);
            if (typeof total === "number") {
                document.querySelectorAll(".lb-count").forEach(el => el.textContent = String(total));
                try { sessionStorage.setItem("website_sale_cart_quantity", String(total)); } catch {}
            }
            message.textContent = typeof warning === "string" && warning ? warning :
                qty === old ? "Quantity unchanged. Check availability." :
                qty === 0 ? "Removed from basket" : "In basket · " + qty;
        } catch {
            message.textContent = "Could not confirm. Check your basket before retrying.";
        }
    }
    document.addEventListener("click", event => {
        const button = event.target.closest(".lb-basket-control button[data-change]");
        if (!button) return;
        event.preventDefault();
        const box = button.closest(".lb-basket-control");
        if (box.getAttribute("aria-busy") === "true") return;
        box.setAttribute("aria-busy", "true");
        box.querySelectorAll("button").forEach(el => el.disabled = true);
        box.querySelector(".lb-message").textContent = "Updating…";
        queue = queue.then(() => update(box, Number(button.dataset.change))).finally(() => {
            box.setAttribute("aria-busy", "false");
            box.querySelectorAll("button").forEach(el => el.disabled = false);
        }).catch(() => {});
    });
})();
