(() => {
    "use strict";
    let saved = {}, timer, serial = Promise.resolve();
    const buttons = () => document.querySelectorAll("button[data-lb-variant]");
    async function rpc(url, params = {}) {
        const response = await fetch(url, {
            method: "POST", credentials: "same-origin",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({jsonrpc: "2.0", method: "call", id: Date.now(), params}),
        });
        if (!response.ok) throw new Error("Wishlist HTTP " + response.status);
        const data = await response.json();
        if (data.error) throw new Error("Wishlist request failed");
        return data.result;
    }
    function notice(text) {
        const box = document.querySelector(".lb-saved-notice");
        if (!box) return;
        clearTimeout(timer);
        box.querySelector("span").textContent = text;
        box.hidden = false;
        timer = setTimeout(() => { box.hidden = true; }, 4200);
    }
    function render() {
        for (const button of buttons()) {
            const active = Boolean(saved[button.dataset.lbVariant]);
            const label = (active ? "Remove from wishlist: " : "Save to wishlist: ") + button.dataset.label;
            button.setAttribute("aria-pressed", String(active));
            button.setAttribute("aria-label", label);
            button.title = label;
            button.disabled = button.dataset.pending === "1";
        }
        const ids = Object.keys(saved).map(Number);
        for (const el of document.querySelectorAll(".lb-saved-number")) el.textContent = String(ids.length);
        try { sessionStorage.setItem("wishlist_product_ids", JSON.stringify(ids)); } catch {}
    }
    async function sync() {
        const state = await rpc("/lb/wishlist/state");
        if (!state || typeof state !== "object" || Array.isArray(state)) throw new Error("Invalid state");
        saved = state;
        render();
    }
    function load() {
        if (!document.querySelector(".lb-saved-link")) return;
        serial = serial.then(sync).catch(() => notice("Could not load saved items. Refresh to retry."));
    }
    document.addEventListener("click", event => {
        const button = event.target.closest("button[data-lb-variant]");
        if (!button || button.disabled) return;
        event.preventDefault();
        const id = Number(button.dataset.lbVariant);
        const adding = !saved[id];
        button.dataset.pending = "1";
        button.disabled = true;
        serial = serial.then(async () => {
            if (adding && !saved[id]) {
                await rpc("/shop/wishlist/add", {product_id: id});
            } else if (!adding && saved[id]) {
                await rpc("/shop/wishlist/remove/" + Number(saved[id]));
            }
            await sync();
            if (Boolean(saved[id]) !== adding) throw new Error("Change not confirmed");
            notice(adding ? "Saved to wishlist" : "Removed from wishlist");
        }).catch(async () => {
            try { await sync(); } catch {}
            notice("Check your wishlist to confirm the change.");
        }).finally(() => {
            delete button.dataset.pending;
            render();
        });
    });
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", load);
    else load();
    window.addEventListener("pageshow", e => { if (e.persisted) load(); });
    window.addEventListener("focus", load);
})();
