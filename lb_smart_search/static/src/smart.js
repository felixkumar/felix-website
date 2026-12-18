(() => {
    "use strict";
    let serial = 0;
    const dictionary=new Set(["aachi", "aata", "aavin", "almond", "almonds", "amul", "apple", "apples", "arisee", "arisi", "atta", "aval", "baby", "badam", "banana", "bananas", "basmathi", "basmati", "beans", "biscuit", "biscuits", "biskut", "bread", "breakfast", "brinjal", "britannia", "butter", "buttermilk", "cake", "cakes", "carrot", "carrots", "cashew", "cashews", "chai", "chana", "cheese", "chia", "chickpea", "chickpeas", "chili", "chilli", "chillies", "chips", "chocklet", "chocolate", "chocolates", "cleaning", "coconut", "coffee", "colgate", "cookie", "cookies", "coriander", "cucumber", "cumin", "curd", "dal", "dall", "dates", "detergent", "dhal", "dhall", "diaper", "diapers", "dosa", "dosai", "drumstick", "egg", "eggplant", "eggs", "ellu", "elumichai", "ennai", "enney", "excel", "flattened", "flour", "fruit", "fruits", "garlic", "ghee", "gingelly", "ginger", "gothumai", "grapes", "groceries", "grocery", "groundnut", "honey", "horlicks", "idli", "idly", "inji", "jaggery", "jeera", "kaaikari", "kaalai", "kaapi", "kadugu", "kaikari", "kapi", "kathirikai", "kelvaragu", "kezhvaragu", "kitkat", "kondakadalai", "kothamalli", "kothumai", "kulanthai", "kuzhanthai", "lemon", "lemons", "lentils", "maavu", "maggi", "maida", "maligai", "mampazham", "mango", "mangoes", "manjal", "masala", "mathulai", "milagai", "milagu", "milk", "millet", "millets", "mint", "moong", "mor", "more", "mundhiri", "munthiri", "murungakkai", "mustard", "mutta", "muttai", "nallennai", "napkin", "nei", "ney", "nilakadalai", "noodles", "nuts", "oatmeal", "oats", "oil", "oils", "onion", "onions", "orange", "oranges", "paal", "paasi", "pad", "pads", "pal", "palangal", "paneer", "parpasai", "paruppu", "parupu", "pazham", "peanut", "peanuts", "pepper", "perichampazham", "poha", "pomegranate", "ponni", "poondu", "potato", "potatoes", "pudina", "puli", "ragi", "raisin", "raisins", "rava", "ravai", "rawa", "rice", "rotti", "rusk", "sakkarai", "salavai", "salt", "sambar", "sambhar", "sandwich", "sarkarai", "seeni", "seeragam", "semolina", "sesame", "shampoo", "siruthaniyam", "snack", "snacks", "soap", "sooji", "sooriyakanthi", "soppu", "sugar", "sunflower", "surf", "takkali", "tamarind", "tea", "thair", "thakkali", "thanneer", "tharpoosani", "thayir", "theeneer", "then", "theneer", "thenga", "thengai", "thiratchai", "thuvaram", "tomato", "tomatoes", "toor", "toothbrush", "toothpaste", "turmeric", "tuvar", "ulundhu", "ulundu", "unavu", "uppu", "urad", "urulai", "urulaikilangu", "valaipalam", "vazhaipazham", "vegetable", "vegetables", "vellam", "vellarikkai", "vengayam", "vennai", "verkadalai", "water", "watermelon", "wheat", "yoghurt", "yogurt", "அரிசி", "அவல்", "ஆட்டா", "ஆப்பிள்", "ஆரஞ்சு", "இஞ்சி", "இட்லி", "உணவு", "உப்பு", "உருளை", "உருளைக்கிழங்கு", "உலர்", "உளுந்து", "எண்ணெய்", "எண்ணை", "எலுமிச்சை", "எள்", "ஓட்ஸ்", "கடுகு", "கத்தரிக்காய்", "கத்திரிக்காய்", "காபி", "காப்பி", "காய்கறி", "காய்கறிகள்", "காலை", "குக்கீஸ்", "குழந்தை", "கேக்", "கேரட்", "கேழ்வரகு", "கொட்டைகள்", "கொண்டைக்கடலை", "கொத்தமல்லி", "கோதுமை", "சர்க்கரை", "சலவை", "சாக்லெட்", "சாக்லேட்", "சாண்ட்விச்", "சாம்பார்", "சிப்ஸ்", "சியா", "சிறுதானியம்", "சீனி", "சீரகம்", "சீஸ்", "சுத்தப்படுத்துதல்", "சுத்தம்", "சூரியகாந்தி", "சோப்", "சோப்பு", "டயப்பர்", "தக்காளி", "தண்ணீர்", "தயிர்", "தர்பூசணி", "தின்பண்டங்கள்", "தின்பண்டம்", "திராட்சை", "துலக்கி", "துவரம்", "துவரம்பருப்பு", "தேங்காய்", "தேநீர்", "தேன்", "தேயிலை", "தோசை", "நட்ஸ்", "நல்லெண்ணெய்", "நாப்கின்", "நிலக்கடலை", "நீர்", "நூடுல்ஸ்", "நெய்", "நொறுக்குத்தீனி", "பனீர்", "பன்னீர்", "பருப்பு", "பற்பசை", "பல்", "பழங்கள்", "பழம்", "பாசி", "பாசிப்பருப்பு", "பாசுமதி", "பாதாம்", "பால்", "பாஸ்மதி", "பிரஷ்", "பிரெட்", "பிஸ்கட்", "பிஸ்கெட்", "பீன்ஸ்", "புதினா", "புளி", "பூண்டு", "பேரிச்சம்பழம்", "பேஸ்ட்", "பொன்னி", "மசாலா", "மஞ்சள்", "மளிகை", "மாதுளை", "மாம்பழம்", "மாவு", "மிளகாய்", "மிளகு", "முட்டை", "முந்திரி", "முருங்கைக்காய்", "மைதா", "மோர்", "ரவை", "ரஸ்க்", "ராகி", "ரொட்டி", "வாழை", "வாழைப்பழம்", "வெங்காயம்", "வெண்ணெய்", "வெல்லம்", "வெள்ளரிக்காய்", "வேர்க்கடலை", "ஷாம்பு", "ஷாம்பூ"]);
    // Compare Unicode code points with one insertion, deletion, substitution or swap.
    function near(a,b) {
        const x=Array.from(a), y=Array.from(b);
        if (Math.abs(x.length-y.length)>1) return false;
        if (x.length>y.length) return near(b,a);
        let i=0;
        while(i<x.length && x[i]===y[i]) i++;
        if(x.length!==y.length) return x.slice(i).join("")===y.slice(i+1).join("");
        if(i===x.length) return false;
        if(x.slice(i+1).join("")===y.slice(i+1).join("")) return true;
        return x[i]===y[i+1] && x[i+1]===y[i] &&
            x.slice(i+2).join("")===y.slice(i+2).join("");
    }
    function suggestSpelling(query) {
        const words=query.normalize("NFC").split(/\s+/);
        if(words.length>6 || query.length>80) return "";
        let changed=false;
        for(let i=0;i<words.length;i++){
            const w=words[i].toLowerCase();
            if(!/^[a-z\u0b80-\u0bff]{4,24}$/u.test(w) || dictionary.has(w)) continue;
            const matches=w==="biscut"?["biscuit"]:[...dictionary].filter(v=>near(w,v));
            if(matches.length!==1) continue;
            if(changed) return "";
            words[i]=matches[0];
            changed=true;
        }
        const value=words.join(" ");
        return changed && value.length<=80 ? value : "";
    }
    async function smartLookup(query,load){
        const first=await load(query);
        if(first.products.length || first.categories.length) return first;
        const corrected=suggestSpelling(query);
        if(!corrected) return first;
        const result=await load(corrected);
        return result.products.length || result.categories.length ?
            {...result,corrected} : first;
    }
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
            if (data.corrected) row({
                name:"Showing results for “" + data.corrected + "”",
                pack:"Search this spelling · இந்தச் சொல்லைத் தேடவும்",
                url:"/shop?search=" + encodeURIComponent(data.corrected)
            }, "correction");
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
            status.textContent = error ? "Suggestions unavailable" : (data.corrected ? "Showing results for "+data.corrected+". " : "") + count + " suggestions";
            input.setAttribute("aria-expanded","true");
            panel.scrollTop = 0;
        }
        async function lookup(query, token) {
            const controller = new AbortController();
            pending = controller;
            const timeout = setTimeout(() => controller.abort(), 7000);
            try {
                const load = async (query) => {
                const response = await fetch("/lb/live-search/suggest", {
                    method:"POST", credentials:"same-origin", signal:controller.signal,
                    headers:{"Content-Type":"application/json"},
                    body:JSON.stringify({jsonrpc:"2.0",method:"call",params:{query},id:token}),
                });
                if (!response.ok) throw new Error("Search unavailable");
                const {result, error} = await response.json();
                if (error || !Array.isArray(result?.products) || !Array.isArray(result.categories))
                    throw new Error("Unexpected search response");
                return result;
                };
                const result = await smartLookup(query,load);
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
