(() => {
    "use strict";
    function init(){
        const root=document.getElementById("lbph");
        if(!root)return;
        const get=s=>root.querySelector(s);
        const input=get("input[type=file]"), img=get(".lbph-upload img"), edit=get("textarea");
        const read=get("#lbph-read"), ai=get("#lbph-ai"), consent=get("input[type=checkbox]");
        const lang=get("select"), status=get("#lbph-status"), clear=get(".lbph-clear");
        const base="/lb_photo_shopping/static/lib/";
        let photo="",busy=false;
        function lock(active){
            busy=active;
            for(const el of [input,edit,lang,clear,consent,get("button[type=submit]")]) if(el)el.disabled=active;
            read.disabled=active||!photo;
            if(ai)ai.disabled=read.disabled||!consent.checked;
        }
        function reset(){
            photo="";img.hidden=true;img.removeAttribute("src");
            if(consent)consent.checked=false;
            status.textContent="";
        }
        clear.onclick=()=>{reset();input.value="";edit.value="";lock(false);edit.focus();};
        if(consent)consent.onchange=()=>lock(busy);
        input.onchange=async()=>{
            const file=input.files[0];
            if(!file)return;
            reset();lock(true);
            try{
                if(file.size>10485760 || !["image/jpeg","image/png","image/webp"].includes(file.type))throw Error();
                const source=await createImageBitmap(file);
                const scale=Math.min(1,1700/Math.max(source.width,source.height));
                const canvas=document.createElement("canvas");
                canvas.width=Math.round(source.width*scale);canvas.height=Math.round(source.height*scale);
                const ctx=canvas.getContext("2d");ctx.fillStyle="white";ctx.fillRect(0,0,canvas.width,canvas.height);
                ctx.drawImage(source,0,0,canvas.width,canvas.height);source.close();
                photo=canvas.toDataURL("image/jpeg",.88);
                img.src=photo;img.hidden=false;
                status.textContent="Photo ready. Choose a reading option.";
            }catch{status.textContent="Choose a JPEG, PNG or WebP photo under 10 MB.";}
            finally{lock(false);}
        };
        async function local(){
            if(!window.Tesseract)await new Promise((resolve,reject)=>{
                const script=document.createElement("script");
                script.src=base+"tesseract.min.js";script.onload=resolve;script.onerror=reject;document.head.append(script);
            });
            const worker=await window.Tesseract.createWorker(lang.value.split("+"),1,{
                workerPath:base+"worker.min.js",workerBlobURL:false,
                corePath:location.origin+base+"tesseract-core-lstm.wasm.js",
                langPath:location.origin+base.slice(0,-1),
                logger:m=>{if(m.status==="recognizing text")status.textContent="Reading… "+Math.round(m.progress*100)+"%";}
            });
            try{
                await worker.setParameters({tessedit_pageseg_mode:"6"});
                const result=await worker.recognize(photo);
                return result.data.text;
            }finally{await worker.terminate();}
        }
        async function cloud(){
            if(!consent?.checked)return "";
            const response=await fetch("/lb/photo/handwriting",{method:"POST",credentials:"same-origin",
                headers:{"Content-Type":"application/json"},body:JSON.stringify({
                    jsonrpc:"2.0",method:"call",id:1,params:{consent:true,token:get("[name=csrf_token]").value,photo:photo.split(",")[1]}
                })});
            const data=await response.json();
            if(data.result?.error){status.textContent=data.result.error;return null;}
            return data.result?.text;
        }
        async function run(useCloud){
            if(busy||!photo)return;
            if(edit.value.trim() && !confirm("Replace the current list with the photo text?"))return;
            lock(true);
            status.textContent=useCloud?"Reading handwriting…":"Loading the on-device reader…";
            let timer;
            try{
                const text=await Promise.race([useCloud?cloud():local(),new Promise((_,reject)=>{timer=setTimeout(reject,60000);})]);
                if(text===null)return;
                if(!text?.trim())throw Error();
                edit.value=text.trim();
                status.textContent="Review the spelling and pack sizes before searching.";
            }catch{status.textContent="Could not read the list. Try a clearer photo or type your items.";}
            finally{clearTimeout(timer);if(consent)consent.checked=false;lock(false);}
        }
        read.onclick=()=>run(false);
        if(ai)ai.onclick=()=>run(true);
        get("form").addEventListener("submit",e=>{
            const lines=edit.value.split(/\n/).map(s=>s.trim()).filter(Boolean);
            if(busy||!lines.length||lines.length>12||lines.some(s=>s.length>80)||edit.value.length>1600){
                e.preventDefault();status.textContent="Use 1–12 items with at most 80 characters per line.";
            }
        });
    }
    if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
