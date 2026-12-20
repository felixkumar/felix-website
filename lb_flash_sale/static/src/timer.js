(() => {
    "use strict";
    function start(){
        const pad = n => String(n).padStart(2, "0");
        for (const section of document.querySelectorAll(".lb-deal[data-seconds]")) {
            const end = Date.now() + Number(section.dataset.seconds) * 1000;
            const clock = section.querySelector(".lb-clock");
            const label = clock.querySelector("time");
            function tick(){
                if (!section.isConnected) return;
                const seconds = Math.ceil((end - Date.now()) / 1000);
                if (!(seconds > 0)) {
                    section.querySelector(".lb-deal-grid").hidden = true;
                    section.querySelector(".lb-deal-head").hidden = true;
                    section.querySelector(".lb-ended").hidden = false;
                    return;
                }
                const days = Math.floor(seconds / 86400);
                label.textContent = (days ? days + "d " : "") +
                    [Math.floor(seconds / 3600) % 24, Math.floor(seconds / 60) % 60, seconds % 60].map(pad).join(":");
                clock.hidden = false;
                setTimeout(tick, 1000);
            }
            tick();
        }
    }
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
    else start();
})();
