(()=>{"use strict";
const sections=[...document.querySelectorAll("section[data-category]")],buttons=[...document.querySelectorAll("[data-filter]")],input=document.getElementById("evidence-search"),status=document.getElementById("filter-status");
const index=document.getElementById("reader-index"),count=document.getElementById("reader-index-count"),empty=document.getElementById("reader-empty"),reset=document.getElementById("reader-reset");
const indexItems=[...index.querySelectorAll("[data-index-for]")],wide=matchMedia("(min-width:1050px)");
let category="all",scrollFrame=0;
const normalize=s=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().trim();
function render(){const q=normalize(input.value);let visible=0;for(const section of sections){section.hidden=!((category==="all"||section.dataset.category===category)&&normalize([section.querySelector("h2").textContent, section.dataset.keywords].join(" ")).includes(q));if(!section.hidden)visible++}for(const item of indexItems){item.hidden=document.getElementById(item.dataset.indexFor).hidden}status.textContent=visible+" de "+sections.length+" seções";count.textContent=visible+" "+(visible===1?"seção":"seções");empty.hidden=visible!==0;buttons.forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.filter===category)));queueActive();}
function clearFilters(){category="all";input.value="";render();}
function mark(id){for(const item of indexItems){const a=item.querySelector("a");if(item.dataset.indexFor===id)a.setAttribute("aria-current","location");else a.removeAttribute("aria-current");}}
function queueActive(){if(scrollFrame)return;scrollFrame=requestAnimationFrame(()=>{scrollFrame=0;const visible=sections.filter(s=>!s.hidden);if(!visible.length){mark("");return;}const edge=window.innerWidth>=680?150:55;let current=visible[0];for(const section of visible){if(section.getBoundingClientRect().top<=edge)current=section;else break;}if(window.scrollY+window.innerHeight>=document.documentElement.scrollHeight-2)current=visible[visible.length-1];mark(current.id);});}
function target(id){return sections.find(s=>s.id===id);}
function navigate(id,focus){const section=target(id);if(!section)return;if(section.hidden)clearFilters();mark(id);if(focus){if(!wide.matches)index.open=false;requestAnimationFrame(()=>{section.scrollIntoView({block:"start",behavior:"instant"});section.querySelector("h2").focus({preventScroll:true});});}}
buttons.forEach(b=>b.addEventListener("click",()=>{category=b.dataset.filter;render()}));input.addEventListener("input",render);
reset.addEventListener("click",()=>{clearFilters();input.focus();});
indexItems.forEach(item=>item.querySelector("a").addEventListener("click",e=>{if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;e.preventDefault();const id=item.dataset.indexFor;if(location.hash!=="#"+id)history.pushState(null,"","#"+id);navigate(id,true);}));
function updateIndex(){index.open=wide.matches;}
wide.addEventListener("change",updateIndex);updateIndex();window.addEventListener("scroll",queueActive,{passive:true});window.addEventListener("resize",queueActive,{passive:true});
window.addEventListener("hashchange",()=>navigate(location.hash.slice(1),true));
render();navigate(location.hash.slice(1),false);
})();