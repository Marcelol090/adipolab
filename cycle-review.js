"use strict";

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
  document.getElementById("natural-catalog").hidden = ![3, 4, 8].includes(index);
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

