(() => {
    "use strict";
    function init(section) {
        const grid = section.querySelector(".lbp-track");
        if (!grid || grid.dataset.ready) return;
        grid.dataset.ready = "1";
        const prev = section.querySelector("[data-shift='-1']");
        const next = section.querySelector("[data-shift='1']");
        const slider = section.querySelector(".lbp-scroll");
        const cards = grid.querySelectorAll("article[data-group]");
        function sync() {
            const max = Math.max(0, grid.scrollWidth - grid.clientWidth);
            const x = Math.abs(grid.scrollLeft);
            prev.disabled = x <= 1;
            next.disabled = x >= max - 1;
            slider.hidden = max <= 1;
            slider.max = String(max);
            slider.value = String(Math.round(x));
            slider.style.setProperty("--handle", Math.max(32, grid.clientWidth * grid.clientWidth / Math.max(1,grid.scrollWidth)) + "px");
        }
        const sign = () => getComputedStyle(grid).direction === "rtl" ? -1 : 1;
        slider.addEventListener("input", () => {
            grid.scrollLeft = sign() * Number(slider.value);
            sync();
        });
        grid.addEventListener("scroll", sync, {passive:true});
        section.querySelectorAll("[data-shift]").forEach(btn => btn.addEventListener("click", () => {
            const gap = parseFloat(getComputedStyle(grid).columnGap) || 0;
            grid.scrollBy({
                left: sign() * Number(btn.dataset.shift) * (grid.clientWidth + gap),
                behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth"
            });
        }));
        const filters = section.querySelectorAll("button[data-kind]");
        filters.forEach(btn => btn.addEventListener("click", () => {
            filters.forEach(b => b.setAttribute("aria-pressed", String(b === btn)));
            const kind = btn.dataset.kind;
            const more = section.querySelector(".lbp-more");
            if (more && more.getAttribute("href") !== "#note") {
                more.href = "/market/produce?kind=" + (kind === "all" ? cards[0].dataset.group : kind);
            }
            cards.forEach(card => {card.hidden = kind !== "all" && card.dataset.group !== kind;});
            grid.scrollTo({left:0, behavior:"instant"});
            sync();
        }));
        if (window.ResizeObserver) new ResizeObserver(sync).observe(grid);
        window.addEventListener("resize", sync);
        sync();
    }
    const start = () => document.querySelectorAll(".lbp").forEach(init);
    if(document.readyState === "loading") document.addEventListener("DOMContentLoaded",start);
    else start();
})();
