"use strict";

const cycleReview = [
  {
    title: "Linha de base",
    description: "Medidas padronizadas e registro da rotina nas condições habituais.",
    evidence: "O teste do projeto verificou o cálculo do erro. O erro das medidas individuais ainda precisa ser estimado com dados repetidos.",
    criterion: "Comparar leituras do mesmo ponto anatômico e estimar viés e mudança mínima detectável por região.",
    source: "measurements"
  },
  {
    title: "Balanço energético e distribuição",
    description: "Investigar como o peso e a composição corporal variaram entre regiões nos estudos humanos.",
    evidence: "Um estudo de 28 adultos observou acúmulo de gordura tanto no tronco quanto na parte inferior do corpo. As respostas celulares diferiram entre depósitos.",
    criterion: "Comparar gordura glútea, femoral, abdominal e total, com população aplicável, contraste regional definido e incerteza.",
    source: "nutrition-audit"
  },
  {
    title: "Exposição local",
    description: "Revisar cosméticos, procedimentos e ferramentas pelo compartimento que cada estudo mediu.",
    evidence: "A evidência comercial sobre Volufiline mediu a superfície do busto. Estudos de preenchimento também podem medir o volume introduzido.",
    criterion: "Uma alegação de ganho de gordura nativa exige medida regional direta, comparador apropriado, replicação independente e avaliação de segurança.",
    source: "nutrition-audit"
  },
  {
    title: "Identidade e renovação celular",
    description: "Investigar diferenças de expressão entre tecido glúteo e abdominal.",
    evidence: "HOXA10 foi maior no glúteo em 9 de 10 pares exploratórios. HOXA3 apresentou direção diferente da descrita em outra coorte.",
    criterion: "Replicar em coorte independente, com pareamento por doadora, controle de múltiplos testes e análise própria para a coxa.",
    source: "verified-audit"
  },
  {
    title: "Matriz extracelular e fibrose",
    description: "Relacionar marcadores de remodelação com medidas independentes do tecido.",
    evidence: "FN1, COL6A3 e THBS1 permaneceram exploratórios no painel pareado.",
    criterion: "Conferir histologia ou outra medida validada de fibrose no mesmo doador e depósito, com replicação.",
    source: "verified-audit"
  },
  {
    title: "Metabolismo e segurança",
    description: "Revisar marcadores metabólicos, gordura visceral e eventos adversos por população.",
    evidence: "O ensaio IRIS registrou edema durante o uso de pioglitazona na população e indicação estudadas.",
    criterion: "Revisar aplicabilidade e segurança de cada exposição. Tratar eventos de retenção de líquido como desfecho próprio.",
    source: "safety-integrity"
  },
  {
    title: "Fluido, edema e contorno",
    description: "Identificar quando variações de fluido podem afetar o perímetro.",
    evidence: "Estudos por ressonância mediram volume adiposo e sinais relacionados a fluido com métodos próprios.",
    criterion: "Documentar condições de medição e manter o tecido de origem indeterminado quando existe apenas perímetro.",
    source: "measurement-provenance"
  },
  {
    title: "Mensuração regional por imagem",
    description: "Avaliar volume subcutâneo glúteo e femoral com referência aos demais compartimentos.",
    evidence: "A ressonância permite analisar regiões e compartimentos em estudos com cobertura anatômica e segmentação adequadas.",
    criterion: "Usar regiões comparáveis e erro de medição conhecido. Acompanhar fluido, músculo, gordura abdominal e visceral.",
    source: "measurements"
  },
  {
    title: "Multiômica e controle analítico",
    description: "Revisar etapas de XCMS, controles de qualidade e confiança na identificação molecular.",
    evidence: "A auditoria no Neon abrange matrizes processadas. O acervo completo de aquisições brutas permanece pendente.",
    criterion: "Confirmar dados brutos, amostras de controle, brancos e evidência espectral antes de interpretar identificações.",
    source: "verified-audit"
  },
  {
    title: "Persistência",
    description: "Acompanhar os mesmos depósitos ao longo do tempo em dados comparáveis.",
    evidence: "Os estudos de seguimento disponíveis mostram diferenças entre depósitos. A persistência da hipótese do AdipoLab segue em aberto.",
    criterion: "Repetir técnica e limites anatômicos no seguimento, considerando erro, fluidos e composição corporal total.",
    source: "scientific-closure"
  }
];

const screens = [...document.querySelectorAll(".screen")];
const navLinks = [...document.querySelectorAll(".research-dock a")];
const media = matchMedia("(prefers-reduced-motion: reduce)");
const motionSwitch = document.getElementById("motion-switch");
const motionDescription = document.getElementById("motion-description");
let reduceForSession = false;
let activeScreen;

function motionReduced() {
  return media.matches || reduceForSession;
}

function showScreen(focusHeading = false) {
  const requested = location.hash.slice(1);
  const screen = screens.find(section => section.id === requested) ?? screens[0];
  if (!focusHeading && screen === activeScreen) return;
  const changed = activeScreen && activeScreen !== screen;
  activeScreen = screen;
  const heading = screen.querySelector("h1");
  document.querySelector(".skip").setAttribute("href", "#" + heading.id);

  for (const section of screens) {
    section.hidden = section !== screen;
    section.removeAttribute("data-entering");
  }
  if (changed && !motionReduced()) {
    screen.setAttribute("data-entering", "");
  }
  for (const link of navLinks) {
    if (link.hash === "#" + screen.id) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  window.scrollTo(0, 0);
  if (focusHeading) heading.focus({preventScroll: true});
}

if ("scrollRestoration" in history) history.scrollRestoration = "manual";
window.addEventListener("hashchange", () => showScreen());
document.addEventListener("animationend", event => {
  if (event.animationName === "research-enter") event.target.removeAttribute("data-entering");
});
document.addEventListener("click", event => {
  const link = event.target.closest("a[href^='#']");
  if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  if (link.classList.contains("skip")) {
    event.preventDefault();
    activeScreen.querySelector("h1").focus();
    return;
  }
  if (!screens.some(screen => link.hash === "#" + screen.id)) return;
  event.preventDefault();
  if (link.hash !== location.hash) history.pushState(null, "", link.hash);
  showScreen(true);
});
showScreen();
const initialHash = location.hash;
if (initialHash) {
  window.addEventListener("load", () => {
    requestAnimationFrame(() => {
      if (location.hash === initialHash) window.scrollTo(0, 0);
    });
  }, {once: true});
}

const cycleButtons = [...document.querySelectorAll("[data-cycle]")];

function selectCycle(index) {
  const review = cycleReview[index];
  for (const button of cycleButtons) {
    button.setAttribute("aria-pressed", String(Number(button.dataset.cycle) === index));
  }
  document.getElementById("cycle-title").textContent = review.title;
  document.getElementById("cycle-description").textContent = review.description;
  document.getElementById("cycle-evidence").textContent = review.evidence;
  document.getElementById("cycle-criterion").textContent = review.criterion;
  document.getElementById("cycle-number").textContent = "C" + index;
  document.getElementById("record-cycle").textContent = "C" + index;
  document.getElementById("c0-record-link").hidden = index !== 0;
  document.getElementById("cycle-source").setAttribute("href", "./evidence.html#" + review.source);
}

for (const button of cycleButtons) {
  button.addEventListener("click", () => selectCycle(Number(button.dataset.cycle)));
}

function syncMotion() {
  const reduced = motionReduced();
  document.documentElement.toggleAttribute("data-reduce-motion", reduced);
  motionSwitch.setAttribute("aria-checked", String(reduced));
  motionSwitch.disabled = media.matches;
  motionDescription.textContent = media.matches ? "Movimento reduzido pelo sistema." : "Preferência para esta sessão.";
  if (reduced) activeScreen.removeAttribute("data-entering");
}

motionSwitch.hidden = false;
motionSwitch.addEventListener("click", () => {
  reduceForSession = !reduceForSession;
  syncMotion();
});
media.addEventListener("change", syncMotion);
syncMotion();

const rail = document.getElementById("topic-rail");
const cards = [...rail.querySelectorAll("a")];
const controls = document.querySelector(".rail-controls");
const railButtons = [...controls.querySelectorAll("button")];
const position = document.getElementById("rail-position");
const positionText = document.getElementById("rail-position-text");
const dots = [...position.querySelectorAll("i")];

function cardOffsets() {
  const start = cards[0].getBoundingClientRect().left;
  return cards.map(card => card.getBoundingClientRect().left - start);
}

function activeCard(max, offsets) {
  if (max <= 2) return 0;
  if (rail.scrollLeft >= max - 2) return cards.length - 1;
  return offsets.reduce((nearest, offset, index) => (
    Math.abs(offset - rail.scrollLeft) < Math.abs(offsets[nearest] - rail.scrollLeft) ? index : nearest
  ), 0);
}

function syncRail() {
  const max = rail.scrollWidth - rail.clientWidth;
  controls.hidden = position.hidden = max <= 2;
  railButtons[0].disabled = rail.scrollLeft <= 2;
  railButtons[1].disabled = rail.scrollLeft >= max - 2;
  const current = activeCard(max, cardOffsets());
  const message = (current + 1) + " de " + cards.length + " assuntos";
  if (positionText.textContent !== message) positionText.textContent = message;
  dots.forEach((dot, index) => dot.toggleAttribute("data-current", current === index));
}

for (const button of railButtons) {
  button.addEventListener("click", () => {
    const max = rail.scrollWidth - rail.clientWidth;
    const offsets = cardOffsets();
    const target = activeCard(max, offsets) + Number(button.dataset.railStep);
    if (target >= 0 && target < cards.length) {
      rail.scrollTo({left: Math.min(max, offsets[target]), behavior: motionReduced() ? "instant" : "smooth"});
    }
  });
}

rail.addEventListener("scroll", syncRail, {passive: true});
new ResizeObserver(syncRail).observe(rail);
syncRail();
