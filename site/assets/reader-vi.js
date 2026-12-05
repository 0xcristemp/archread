/* Local reading mode; default Vietnamese, independent of stored font/theme/bookmarks. */
(function(){"use strict";
const modes=["vi","both","en"],key="archread-reading-language-v3";
let mode="vi";
try{const old=localStorage.getItem(key);if(modes.includes(old))mode=old}catch(e){}
const panels=[...document.querySelectorAll("[data-reading-panel]")],buttons=[...document.querySelectorAll("[data-reading-mode]")];
function apply(next,persist=true){if(!modes.includes(next))return;mode=next;for(const p of panels)p.hidden=next!=="both"&&p.dataset.readingPanel!==next;for(const b of buttons)b.setAttribute("aria-pressed",String(b.dataset.readingMode===next));if(persist)try{localStorage.setItem(key,next)}catch(e){}}
buttons.forEach(b=>b.addEventListener("click",()=>apply(b.dataset.readingMode)));
function hashTarget(){if(!location.hash)return;let id;try{id=decodeURIComponent(location.hash.slice(1))}catch(e){return}if(/^d[1-5]$/.test(id)&&mode!=="en"){const vi=document.getElementById("vi-"+id);if(vi){requestAnimationFrame(()=>vi.scrollIntoView());return}}const el=document.getElementById(id);if(!el)return;const panel=el.closest("[data-reading-panel]");if(panel&&panel.hidden){apply(panel.dataset.readingPanel,false);requestAnimationFrame(()=>el.scrollIntoView())}}
apply(mode,false);hashTarget();addEventListener("hashchange",hashTarget);
})();
