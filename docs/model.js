(() => {
  const ctrlN = document.getElementById("ctrl-n");
  const ctrlTheta = document.getElementById("ctrl-theta");
  const ctrlS = document.getElementById("ctrl-s");
  const slide4 = document.getElementById("slide-4");
  const btnAuto = document.getElementById("btn-autodemo");
  const tipTitle = document.getElementById("sim-tip-title");
  const tipBody = document.getElementById("sim-tip-body");
  if (!ctrlN || !ctrlTheta || !ctrlS) return;

  const steps = [
    {
      n: 2, theta: 0.80, s: 1.20,
      title: "1/6 · Baseline (Kyrgyz–Tajik)",
      text: "n=2 countries (100 states). Moderate θ=0.80 & s=1.20 give 1.62x outer-tail support ($129.6M cap) while keeping the median core fixed."
    },
    {
      n: 2, theta: 0.25, s: 1.20,
      title: "2/6 · Calm-Regime Rotation (θ ↓)",
      text: "Small θ=0.25 means regimes are weakly coupled — Envelope Gain drops to 1.07x so calm years stay unbloated."
    },
    {
      n: 2, theta: 1.40, s: 1.20,
      title: "3/6 · Crisis-Regime Rotation (θ ↑)",
      text: "High θ=1.40 rotates into coupled cross-border stress — Envelope Gain rises to 2.16x ($173.1M cap) to absorb joint shock."
    },
    {
      n: 3, theta: 1.15, s: 2.00,
      title: "4/6 · 3-Country Regional Pool (n = 3)",
      text: "Adding a 3rd CAREC country jumps classical tables to 1,000 states; higher scale s=2.00 expands outer support to 2.66x."
    },
    {
      n: 4, theta: 1.30, s: 2.50,
      title: "5/6 · Deviance Cap Active (c_cap = 2.5)",
      text: "At n=4 (10,000 states), min(2.5, |s|·sin²θ) caps Envelope Gain at 3.32x — preventing runaway premiums."
    },
    {
      n: 5, theta: 1.57, s: 2.50,
      title: "6/6 · Full 5-Country CAREC Pool (n = 5)",
      text: "100,000 annual states! Exact classical tables explode, while the quantum sampler stays compact and bounded at 3.50x ($280.0M cap)."
    }
  ];

  let stepIdx = 0;
  let autoPlay = true;

  function render(customTitle, customText) {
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
    if (tipTitle && tipBody) {
      if (customTitle) {
        tipTitle.textContent = customTitle;
        tipBody.textContent = customText;
      } else {
        tipTitle.textContent = `Manual Exploration (n=${n}, θ=${theta.toFixed(2)}, s=${s.toFixed(2)})`;
        tipBody.textContent = `${Math.pow(10, n).toLocaleString()} annual states · Envelope Gain ${gain.toFixed(2)}x · US$80M tail bounded at $${(80.0 * gain).toFixed(1)}M.`;
      }
    }
  }

  function applyStep(idx) {
    const st = steps[idx];
    ctrlN.value = st.n;
    ctrlTheta.value = st.theta;
    ctrlS.value = st.s;
    render(st.title, st.text);
  }

  function syncButton() {
    if (!btnAuto) return;
    btnAuto.innerHTML = autoPlay ? "&#9646;&#9646; Auto-demo (1s)" : "&#9654; Resume demo";
  }

  function pauseAuto() {
    if (!autoPlay) return;
    autoPlay = false;
    syncButton();
  }

  ctrlN.addEventListener("input", () => { pauseAuto(); render(); });
  ctrlTheta.addEventListener("input", () => { pauseAuto(); render(); });
  ctrlS.addEventListener("input", () => { pauseAuto(); render(); });

  btnAuto?.addEventListener("click", () => {
    autoPlay = !autoPlay;
    syncButton();
    if (autoPlay) applyStep(stepIdx);
  });

  setInterval(() => {
    if (!autoPlay) return;
    if (slide4 && !slide4.classList.contains("active")) return;
    stepIdx = (stepIdx + 1) % steps.length;
    applyStep(stepIdx);
  }, 1000);

  applyStep(0);
})();
