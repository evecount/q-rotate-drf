(() => {
  const slides = Array.from(document.querySelectorAll(".slide"));
  const bar = document.getElementById("progress-bar");
  const notesDrawer = document.getElementById("notes-drawer");
  const notesBody = document.getElementById("notes-body");
  const gridOverlay = document.getElementById("grid-overlay");
  const gridItems = document.getElementById("grid-items");
  const tableOverlay = document.getElementById("table-overlay");

  let idx = 0;

  function show(n) {
    idx = Math.max(0, Math.min(slides.length - 1, n));
    slides.forEach((s, i) => s.classList.toggle("active", i === idx));
    if (bar) bar.style.width = `${((idx + 1) / slides.length) * 100}%`;
    const notes = slides[idx].querySelector(".speaker-notes");
    if (notesBody) notesBody.innerHTML = notes ? notes.innerHTML : "<p>No speaker notes for this slide.</p>";
    history.replaceState(null, "", `#slide-${idx + 1}`);
  }

  function buildGrid() {
    if (!gridItems) return;
    gridItems.innerHTML = "";
    slides.forEach((s, i) => {
      const card = document.createElement("div");
      card.className = "grid-card";
      card.innerHTML = `<div style="color:#f5b950;font-size:12px;margin-bottom:6px">SLIDE ${i + 1}</div><strong>${s.dataset.title || `Slide ${i + 1}`}</strong>`;
      card.onclick = () => { gridOverlay.hidden = true; show(i); };
      gridItems.appendChild(card);
    });
  }

  document.addEventListener("keydown", (e) => {
    if (e.target.tagName === "INPUT") return;
    if (e.key === "ArrowRight" || e.key === " ") { e.preventDefault(); show(idx + 1); }
    else if (e.key === "ArrowLeft") { e.preventDefault(); show(idx - 1); }
    else if (e.key.toLowerCase() === "s") { notesDrawer.hidden = !notesDrawer.hidden; }
    else if (e.key.toLowerCase() === "g") { buildGrid(); gridOverlay.hidden = !gridOverlay.hidden; }
    else if (e.key.toLowerCase() === "i" && tableOverlay) { tableOverlay.hidden = !tableOverlay.hidden; }
    else if (e.key === "Escape") { notesDrawer.hidden = true; gridOverlay.hidden = true; if (tableOverlay) tableOverlay.hidden = true; }
    else if (/^[1-9]$/.test(e.key)) { const t = parseInt(e.key, 10) - 1; if (t < slides.length) show(t); }
  });

  document.getElementById("close-notes")?.addEventListener("click", () => { notesDrawer.hidden = true; });
  document.getElementById("close-grid")?.addEventListener("click", () => { gridOverlay.hidden = true; });
  document.getElementById("btn-table")?.addEventListener("click", () => { if (tableOverlay) tableOverlay.hidden = !tableOverlay.hidden; });
  document.getElementById("close-table")?.addEventListener("click", () => { if (tableOverlay) tableOverlay.hidden = true; });
  tableOverlay?.addEventListener("click", (e) => { if (e.target === tableOverlay) tableOverlay.hidden = true; });

  // Clickable Prev / Next floating pills + Slide 1 arrow pill
  document.querySelectorAll(".pill-arrow").forEach((el) => {
    el.style.cursor = "pointer";
    el.addEventListener("click", () => show(idx + 1));
  });

  const nav = document.createElement("div");
  nav.style.cssText = "position:fixed;top:36px;left:50%;transform:translateX(-50%);display:flex;gap:8px;z-index:55;";
  const btnStyle = "background:#1b1b19;color:#fff;border:1px solid #1b1b19;border-radius:999px;padding:6px 15px;font-size:12px;font-weight:700;cursor:pointer;";
  nav.innerHTML = `<button id="btn-prev" type="button" style="${btnStyle}">&larr; Prev</button><button id="btn-next" type="button" style="${btnStyle}">Next &rarr;</button><button id="btn-notes" type="button" style="background:#e6eeaa;color:#1b1b19;border:1px solid #1b1b19;border-radius:999px;padding:6px 13px;font-size:12px;font-weight:700;cursor:pointer;">Notes (S)</button>`;
  document.body.appendChild(nav);
  document.getElementById("btn-prev").addEventListener("click", () => show(idx - 1));
  document.getElementById("btn-next").addEventListener("click", () => show(idx + 1));
  document.getElementById("btn-notes").addEventListener("click", () => { notesDrawer.hidden = !notesDrawer.hidden; });

  const hashMatch = location.hash.match(/^#slide-(\d+)$/);
  show(hashMatch ? parseInt(hashMatch[1], 10) - 1 : 0);

  // Subtle 1-second sequential spotlight on Slides 1, 2, 3, 5, 6, 7 (Slide 4 has its own 1s slider demo)
  let pulseTick = 0;
  setInterval(() => {
    const active = slides[idx];
    if (!active || active.id === "slide-4") return;
    document.querySelectorAll(".step-active").forEach((el) => el.classList.remove("step-active"));
    let targets = [];
    if (active.id === "slide-1") targets = Array.from(active.querySelectorAll(".flow-pills span"));
    else if (active.id === "slide-2") targets = Array.from(active.querySelectorAll(".two-col > div"));
    else if (active.id === "slide-3") targets = Array.from(active.querySelectorAll(".three-col > div"));
    else if (active.id === "slide-5") targets = Array.from(active.querySelectorAll(".three-col > div"));
    else if (active.id === "slide-6") targets = Array.from(active.querySelectorAll(".four-col > div"));
    else if (active.id === "slide-7") targets = Array.from(active.querySelectorAll(".two-col > div"));
    if (targets.length > 0) {
      targets[pulseTick % targets.length].classList.add("step-active");
      pulseTick++;
    }
  }, 1000);
})();
