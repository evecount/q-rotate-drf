(() => {
  const slides = Array.from(document.querySelectorAll(".slide"));
  const bar = document.getElementById("progress-bar");
  const notesDrawer = document.getElementById("notes-drawer");
  const notesBody = document.getElementById("notes-body");
  const gridOverlay = document.getElementById("grid-overlay");
  const gridItems = document.getElementById("grid-items");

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
    else if (e.key === "Escape") { notesDrawer.hidden = true; gridOverlay.hidden = true; }
    else if (/^[1-9]$/.test(e.key)) { const t = parseInt(e.key, 10) - 1; if (t < slides.length) show(t); }
  });

  document.getElementById("close-notes")?.addEventListener("click", () => { notesDrawer.hidden = true; });
  document.getElementById("close-grid")?.addEventListener("click", () => { gridOverlay.hidden = true; });

  const hashMatch = location.hash.match(/^#slide-(\d+)$/);
  show(hashMatch ? parseInt(hashMatch[1], 10) - 1 : 0);
})();
