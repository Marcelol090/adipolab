"use strict";

(() => {
  const workspace = document.getElementById("private-mobile-template");
  const evidence = document.getElementById("private-evidence-template");
  const header = document.querySelector("body > header#topbar");
  const main = document.querySelector("body > main");
  const title = document.getElementById("topbarTitle");
  const oldDock = document.querySelector("body > .tabbar");
  if (!workspace || !evidence) return;
  if (!header || !main || !title || !oldDock || typeof window.switchTab !== "function" || typeof cycleReview === "undefined") {
    document.body.prepend(evidence.content.cloneNode(true));
    return;
  }

  const originalViews = [...main.querySelectorAll(":scope > .view")];
  const archiveViews = new Set(["dieta", "ativos", "ciclos", "compras"]);
  const fragment = workspace.content.cloneNode(true);
  const bar = fragment.querySelector(".private-app-bar");
  const dock = fragment.querySelector("#private-nav");
  const privateViews = [...fragment.querySelectorAll(".private-view")];
  const notice = document.getElementById("researchNotice");

  bar.querySelector(".private-header-context").append(title);
  for (const child of header.children) child.hidden = true;
  oldDock.hidden = true;
  header.append(bar);
  main.prepend(...privateViews);
  header.after(dock);

  const evidencePanel = document.getElementById("private-evidence-content");
  if (notice) evidencePanel.append(notice);
  evidencePanel.append(evidence.content.cloneNode(true));
  evidencePanel.querySelector(".notice-session")?.remove();

  const reviewLink = evidencePanel.querySelector(".review-cta");
  if (reviewLink) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = reviewLink.className;
    button.textContent = reviewLink.textContent;
    button.dataset.privateTarget = "diario";
    button.dataset.journalAnchor = "note-food";
    reviewLink.replaceWith(button);
  }

  const settings = [
    ["settingsBtn", "Dados e configurações", "filter"],
    ["themeBtn", "Alternar tema", "moon"],
    ["researchInfo", "Sobre a pesquisa", "info"]
  ];
  const preferences = document.getElementById("private-preferences");
  for (const [id, label, iconName] of settings) {
    const existing = document.getElementById(id);
    if (!existing) continue;
    const button = document.createElement("button");
    button.type = "button";
    const icon = document.createElement("span");
    icon.className = "ui-glyph glyph-" + iconName;
    icon.setAttribute("aria-hidden", "true");
    button.append(icon, document.createTextNode(label));
    button.addEventListener("click", () => existing.click());
    preferences.append(button);
  }

  const knownViews = new Map([...privateViews, ...originalViews].map(view => [view.id.slice(5), view]));
  const measureView = knownViews.get("medidas");
  if (measureView) {
    const action = document.createElement("button");
    action.type = "button";
    action.className = "private-primary private-measure-link";
    action.dataset.privateTarget = "diario";
    action.dataset.journalAnchor = "record-title";
    action.textContent = "Registrar no diário C0";
    measureView.querySelector(".page-head")?.after(action);
  }

  for (const [name, view] of knownViews) {
    if (!archiveViews.has(name)) continue;
    const context = document.createElement("span");
    context.className = "private-archive-label";
    context.textContent = "Arquivo anterior";
    view.prepend(context);
  }

  const picker = document.getElementById("private-cycle-picker");
  const cycleActions = cycleReview.map((entry, index) => {
    const item = document.createElement("button");
    item.type = "button";
    item.textContent = "C" + index;
    item.setAttribute("aria-label", "C" + index + ", " + entry.title);
    item.setAttribute("aria-controls", "private-cycle-detail");
    item.addEventListener("click", () => selectCycle(index));
    picker.append(item);
    return item;
  });

  const cycleNavigation = document.createElement("nav");
  cycleNavigation.className = "private-cycle-actions";
  cycleNavigation.setAttribute("aria-label", "Percorrer etapas do estudo");
  const previous = document.createElement("button");
  const next = document.createElement("button");
  let currentCycle = 0;
  for (const button of [previous, next]) {
    button.type = "button";
    button.className = "private-primary";
    cycleNavigation.append(button);
  }
  previous.textContent = "Etapa anterior";
  previous.onclick = () => selectCycle(currentCycle - 1, true);
  next.onclick = () => selectCycle(currentCycle + 1, true);
  document.getElementById("private-cycle-detail").append(cycleNavigation);

  function selectCycle(index, announce = false) {
    if (index < 0 || index >= cycleReview.length) return;
    currentCycle = index;
    previous.hidden = index === 0;
    next.hidden = index === cycleReview.length - 1;
    next.textContent = "Avançar para C" + (index + 1);
    const cycle = cycleReview[index];
    cycleActions.forEach((button, position) => button.setAttribute("aria-pressed", String(position === index)));
    document.getElementById("private-cycle-name").textContent = cycle.title;
    if (announce) {
      const heading = document.getElementById("private-cycle-name");
      focusElement(heading);
      heading.scrollIntoView({block: "center"});
    }
    document.getElementById("private-cycle-description").textContent = cycle.description;
    document.getElementById("private-cycle-evidence").textContent = cycle.evidence;
    document.getElementById("private-cycle-criterion").textContent = cycle.criterion;
    document.getElementById("private-cycle-journal").hidden = index !== 0;
    document.getElementById("private-cycle-source").setAttribute("href", "/evidence.html#" + cycle.source);
  }

  const slot = document.getElementById("private-journal-slot");
  const journalStatus = document.getElementById("private-journal-status");
  const journalNav = document.querySelector(".private-journal-nav");
  let frame, journal, journalResize, pendingAnchor, activeView;
  let leaving = false;

  function focusElement(element) {
    if (!element) return;
    if (!element.matches("a[href], button, input, select, textarea, [tabindex]")) element.tabIndex = -1;
    element.focus({preventScroll: true});
  }

  function jumpInJournal(id) {
    const target = journal?.getElementById(id);
    if (!target) return;
    const element = target.matches("input, textarea") ? target.closest("label") ?? target : target;
    requestAnimationFrame(() => {
      if (activeView !== "diario") return;
      focusElement(element);
      const offset = frame.getBoundingClientRect().top + element.getBoundingClientRect().top;
      const chromeHeight = header.offsetHeight + journalNav.offsetHeight +
        (matchMedia("(min-width: 920px)").matches ? dock.offsetHeight : 0);
      window.scrollTo(0, Math.max(0, scrollY + offset - chromeHeight - 12));
    });
  }

  function syncJournalTheme() {
    journal?.documentElement.classList.toggle("dark", document.documentElement.classList.contains("dark"));
  }

  new MutationObserver(syncJournalTheme).observe(document.documentElement, {attributeFilter: ["class"]});

  function openJournal() {
    if (frame) return;
    frame = document.createElement("iframe");
    frame.className = "private-journal-frame";
    frame.title = "Diário protegido C0";
    frame.src = "/c0.html";
    frame.addEventListener("load", () => {
      journalResize?.disconnect();
      journal = frame.contentDocument;
      const content = journal?.querySelector("main");
      if (!content || !journal.getElementById("session-form")) {
        journalStatus.textContent = "Arquivo do diário indisponível.";
        return;
      }

      journal.documentElement.setAttribute("data-private-embed", "");
      syncJournalTheme();
      const resize = () => {
        const height = Math.ceil(content.getBoundingClientRect().height);
        if (height > 0) frame.style.height = height + 2 + "px";
      };
      journalResize = new ResizeObserver(resize);
      journalResize.observe(content);
      resize();
      journalStatus.hidden = true;
      journal.addEventListener("click", event => {
        const link = event.target.closest("a[href^='#']");
        const id = link?.hash.slice(1);
        if (!id || !journal.getElementById(id)) return;
        event.preventDefault();
        jumpInJournal(id);
      });
      if (pendingAnchor) jumpInJournal(pendingAnchor);
    });
    slot.append(frame);
  }

  function selectView(name, anchor, focus = true) {
    const view = knownViews.get(name);
    if (!view) return;
    activeView = name;
    window.switchTab(name);
    const activeDock = archiveViews.has(name) ? "mais" : name;
    for (const button of dock.querySelectorAll("[data-tab]")) {
      if (button.dataset.tab === activeDock) button.setAttribute("aria-current", "page");
      else button.removeAttribute("aria-current");
    }
    if (archiveViews.has(name)) title.textContent = "Arquivo";
    if (focus) focusElement(view.querySelector("h1, .page-title"));
    if (name === "diario") {
      pendingAnchor = anchor;
      openJournal();
      if (anchor && journal) jumpInJournal(anchor);
    } else {
      pendingAnchor = null;
    }
  }

  function hasDraft() {
    return Boolean(journal?.documentElement.hasAttribute("data-session-dirty"));
  }

  document.addEventListener("click", event => {
    const action = event.target.closest("[data-private-target]");
    if (!action) return;
    selectView(action.dataset.privateTarget, action.dataset.journalAnchor);
  });

  document.getElementById("private-exit").addEventListener("click", () => {
    if (hasDraft() && !window.confirm("Há alterações na sessão C0. Sair sem baixar uma cópia protegida?")) return;
    leaving = true;
    window.location.replace("/index.html");
  });
  window.addEventListener("beforeunload", event => {
    if (leaving || !hasDraft()) return;
    event.preventDefault();
    event.returnValue = "";
  });
  window.addEventListener("pageshow", event => {
    if (event.persisted) window.location.replace("/index.html");
  });

  const viewport = document.querySelector('meta[name="viewport"]');
  viewport?.setAttribute("content", "width=device-width, initial-scale=1, viewport-fit=cover");
  document.documentElement.classList.add("adipolab-private");
  selectCycle(0);
  selectView("inicio", null, false);
})();
