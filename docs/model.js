(() => {
  const ctrlN = document.getElementById("ctrl-n");
  const ctrlTheta = document.getElementById("ctrl-theta");
  const ctrlS = document.getElementById("ctrl-s");
  if (!ctrlN || !ctrlTheta || !ctrlS) return;

  function update() {
    const n = parseInt(ctrlN.value, 10);
    const theta = parseFloat(ctrlTheta.value);
    const s = parseFloat(ctrlS.value);
    const gain = 1.0 + Math.min(2.5, Math.abs(s) * Math.pow(Math.sin(theta), 2));
    document.getElementById("val-n").textContent = n;
    document.getElementById("val-theta").textContent = theta.toFixed(2);
    document.getElementById("val-s").textContent = s.toFixed(2);
    document.getElementById("out-states").textContent = Math.pow(10, n).toLocaleString();
    document.getElementById("out-gain").textContent = `${gain.toFixed(2)}x`;
    document.getElementById("out-tail").textContent = `${(80.0 * gain).toFixed(1)}M`;
  }

  ctrlN.addEventListener("input", update);
  ctrlTheta.addEventListener("input", update);
  ctrlS.addEventListener("input", update);
  update();
})();
