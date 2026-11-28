(()=>{"use strict";
 if("scrollRestoration" in history)history.scrollRestoration="manual";
 const screens=Array.from(document.querySelectorAll(".screen"));
 const links=Array.from(document.querySelectorAll(".nav a"));
 const allowed=new Set(screens.map(s=>s.id));
 function show(){const requested=location.hash.slice(1);const id=allowed.has(requested)?requested:"overview";document.body.dataset.view=id;screens.forEach(s=>{s.hidden=s.id!==id});links.forEach(a=>a.hash==="#"+id?a.setAttribute("aria-current","page"):a.removeAttribute("aria-current"));window.scrollTo(0,0);requestAnimationFrame(()=>requestAnimationFrame(()=>window.scrollTo(0,0)));}
 window.addEventListener("hashchange",show);window.addEventListener("load",()=>requestAnimationFrame(()=>requestAnimationFrame(()=>window.scrollTo(0,0))),{once:true});show();
 const buttons=Array.from(document.querySelectorAll("[data-cycle]"));
 function select(n){if(!Number.isInteger(n)||n<0||n>9)return;buttons.forEach(b=>b.setAttribute("aria-pressed",String(Number(b.dataset.cycle)===n)));document.getElementById("cycle-title").textContent=n===0?"Observação basal":"Ciclo "+String(n).padStart(2,"0");document.getElementById("cycle-description").textContent=n===0?"Nenhuma mensuração individual foi importada.":"Resultados individuais e datas não estão disponíveis.";document.getElementById("cycle-number").textContent="C"+n;document.getElementById("record-cycle").textContent="C"+n;document.getElementById("selected-archive").src="./assets/adipolab-v4/04-cycle-identifiers/cycle-c"+n+"-archive.svg";}
 buttons.forEach(b=>b.addEventListener("click",()=>select(Number(b.dataset.cycle))));
})();