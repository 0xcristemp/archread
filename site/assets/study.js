/* Explicit progress, local to this browser. Never mark a step simply for opening a page. */
(function(){"use strict";
const STORE="archread-study-progress-v1";
function clean(raw,steps){
    const allowed=new Set(steps.map(x=>x.key)),done={};
    if(raw&&typeof raw.done==="object"&&raw.done!==null)for(const k of Object.keys(raw.done))if(allowed.has(k)&&raw.done[k]===true)done[k]=true;
    return {version:1,done};
}
function metrics(steps,state,domain=0){
    const list=steps.filter(x=>!domain||x.domain===domain);
    const groups=new Map();
    for(const x of list){const item=groups.get(x.objective)||[];item.push(x);groups.set(x.objective,item);}
    return {done:list.filter(x=>state.done[x.key]===true).length,total:list.length,topics:[...groups.values()].filter(items=>items.length===2&&items.every(x=>state.done[x.key]===true)).length,topicTotal:groups.size};
}
function nextStep(steps,state){return steps.find(x=>state.done[x.key]!==true)||null;}
if(typeof module==="object"&&module.exports){module.exports={clean,metrics,nextStep};return;}
const source=document.getElementById("study-plan");if(!source)return;
let steps;
try{steps=JSON.parse(source.textContent);}catch(e){return;}
if(!Array.isArray(steps)||steps.length!==60||steps.some(x=>!/^((learn)|(apply))-[1-5]-[1-7]$/.test(x.key)||x.url!==x.key+".html"||typeof x.objective!=="string"))return;
const allowed=new Set(steps.map(x=>x.key));
const all=selector=>Array.from(document.querySelectorAll(selector));
let state,storageAvailable=true;
function load(){try{return clean(JSON.parse(localStorage.getItem(STORE)||"null"),steps);}catch(e){storageAvailable=false;return clean(null,steps);}}
state=load();
function save(){try{localStorage.setItem(STORE,JSON.stringify(state));}catch(e){storageAvailable=false;}}
function setDone(key,value){
    if(!allowed.has(key))return;
    // Merge recent progress from another tab before this explicit action.
    if(storageAvailable){try{const newest=JSON.parse(localStorage.getItem(STORE)||"null");if(newest)state=clean(newest,steps);}catch(e){storageAvailable=false;}}
    if(value)state.done[key]=true;else delete state.done[key];
    save();render();
}
function render(){
    for(const x of all("[data-study-status]")){
        x.textContent=state.done[x.dataset.studyStatus]?"✓":"";
    }
    for(const x of all("[data-study-step]")){
        const key=x.dataset.studyStep, step=steps.find(t=>t.key===key);
        if(!step)continue;
        x.setAttribute("aria-label",step.objective+" · "+(step.phase==="learn"?"Lý thuyết":"Vận dụng")+(state.done[key]?" · Đã học":" · Chưa đánh dấu"));
    }
    for(const x of all("[data-study-domain]")){
        const m=metrics(steps,state,Number(x.dataset.studyDomain));
        x.textContent=m.topics+"/"+m.topicTotal;
        x.title=m.topics+" trong "+m.topicTotal+" chủ đề hoàn thành";
        x.setAttribute("aria-label",x.title);
    }
    for(const x of all("[data-study-progress]")){
        const m=metrics(steps,state,Number(x.dataset.studyProgress));
        x.querySelector("[data-study-progress-text]").textContent=m.done+"/"+m.total+" bước";
        x.querySelector("[data-study-progress-fill]").style.width=(100*m.done/Math.max(m.total,1))+"%";
        x.querySelector("[role=progressbar]").setAttribute("aria-valuenow",String(m.done));
        x.querySelector("[data-study-topic-text]").textContent=m.topics+"/"+m.topicTotal+" chủ đề đã hoàn thành cả hai bước."+(!storageAvailable?" Trình duyệt không cho lưu tiến độ.":"");
    }
    const next=nextStep(steps,state),m=metrics(steps,state);
    for(const x of all("[data-study-resume]")){
        x.href=next?next.url:"practice.html";
        x.textContent=next?(m.done===0?"Bắt đầu bài 1.1 →":"Học tiếp "+next.objective+" →"):"Đã học đủ · Thực hành →";
    }
    for(const x of all("[data-study-resume-caption]"))x.textContent=next?next.title+" · "+(next.phase==="learn"?"Lý thuyết":"Vận dụng"):"Đã đánh dấu cả 60 bước. Tiếp tục với các tình huống và bộ đề.";
    for(const x of all("[data-study-toggle]")){
        const done=!!state.done[x.dataset.studyToggle];
        x.hidden=false;
        x.setAttribute("aria-pressed",String(done));
        x.textContent=done?"✓ Đã học · bỏ đánh dấu":"Đánh dấu đã học";
    }
}
for(const x of all("[data-study-toggle]"))x.addEventListener("click",()=>setDone(x.dataset.studyToggle,!state.done[x.dataset.studyToggle]));
for(const x of all("[data-study-complete]"))x.addEventListener("click",event=>{
    // A modified click opens another tab without recording completion.
    if(event.defaultPrevented||event.button!==0||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
    setDone(x.dataset.studyComplete,true);
});
window.addEventListener("storage",event=>{if(event.key===STORE||event.key===null){state=load();render();}});
window.addEventListener("pageshow",()=>{state=load();render();});
render();
})();
