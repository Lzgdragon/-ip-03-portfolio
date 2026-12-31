/* 鼠标动态跟随效果：柔光 + 弹性圆环 + 拖尾 + 点击涟漪 */
(function () {
  const fine = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!fine || reduce) return;

  const glow = document.createElement("div");
  glow.className = "cf-glow";

  const trails = Array.from({ length: 4 }, (_, i) => {
    const el = document.createElement("div");
    el.className = "cf-trail";
    el.style.setProperty("--o", String(0.3 - i * 0.06));
    return { el, x: innerWidth / 2, y: innerHeight / 2 };
  });

  const ring = document.createElement("div");
  ring.className = "cf-ring";
  const label = document.createElement("span");
  label.className = "cf-label";
  ring.appendChild(label);

  const dot = document.createElement("div");
  dot.className = "cf-dot";

  document.body.append(glow, ...trails.map((t) => t.el), ring, dot);

  const state = {
    mx: innerWidth / 2, my: innerHeight / 2,
    gx: innerWidth / 2, gy: innerHeight / 2,
    rx: innerWidth / 2, ry: innerHeight / 2,
    dx: innerWidth / 2, dy: innerHeight / 2,
    scale: 1, targetScale: 1,
    active: false, hovering: false
  };

  const lerp = (a, b, t) => a + (b - a) * t;

  function setPosition(clientX, clientY, frame) {
    let x = clientX;
    let y = clientY;
    if (frame) {
      const rect = frame.getBoundingClientRect();
      x += rect.left;
      y += rect.top;
    }
    if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) return;
    state.mx = x;
    state.my = y;
    if (!state.active) {
      state.active = true;
      state.gx = state.rx = state.dx = x;
      state.gy = state.ry = state.dy = y;
      trails.forEach((t) => { t.x = x; t.y = y; });
      glow.classList.add("is-on");
      ring.classList.add("is-on");
      dot.classList.add("is-on");
      trails.forEach((t) => t.el.classList.add("is-on"));
    }
    updateHover(x, y, frame);
  }

  function updateHover(x, y, frame) {
    const doc = frame ? frame.contentDocument : document;
    let el = null;
    try { el = doc.elementFromPoint(x - (frame ? frame.getBoundingClientRect().left : 0), y - (frame ? frame.getBoundingClientRect().top : 0)); } catch (e) {}
    const interactive = el && el.closest ? el.closest("a, button, [data-open], .work-card, .hero-art, .work-visual, .work-stage, .exhibit, .live-frame, .exhibit-stage") : null;
    const nextHover = Boolean(interactive);
    if (nextHover !== state.hovering) {
      state.hovering = nextHover;
      state.targetScale = nextHover ? 1.85 : 1;
      ring.classList.toggle("is-hover", nextHover);
      dot.classList.toggle("is-hover", nextHover);
      if (interactive && interactive.hasAttribute("data-open")) {
        label.textContent = interactive.classList.contains("btn-moss") ? "PLAY" : "OPEN";
        ring.classList.add("has-label");
      } else if (interactive && interactive.tagName === "A") {
        label.textContent = "GO";
        ring.classList.add("has-label");
      } else {
        label.textContent = "";
        ring.classList.remove("has-label");
      }
    }
  }

  function onMove(e, frame) {
    setPosition(e.clientX, e.clientY, frame);
  }

  function ripple(x, y) {
    const r = document.createElement("div");
    r.className = "cf-ripple";
    r.style.left = x + "px";
    r.style.top = y + "px";
    document.body.appendChild(r);
    r.addEventListener("animationend", () => r.remove());
  }

  function onClick(e, frame) {
    let x = e.clientX;
    let y = e.clientY;
    if (frame) {
      const rect = frame.getBoundingClientRect();
      x += rect.left;
      y += rect.top;
    }
    ripple(x, y);
  }

  function bindDocument(doc, frame) {
    doc.addEventListener("mousemove", (e) => onMove(e, frame), { passive: true });
    doc.addEventListener("mousedown", (e) => onClick(e, frame), { passive: true });
    doc.addEventListener("mouseleave", () => {
      if (!frame) {
        state.active = false;
        glow.classList.remove("is-on");
        ring.classList.remove("is-on");
        dot.classList.remove("is-on");
        trails.forEach((t) => t.el.classList.remove("is-on"));
      }
    });
  }

  bindDocument(document, null);

  function attachFrames() {
    document.querySelectorAll("iframe").forEach((frame) => {
      try {
        const doc = frame.contentDocument;
        if (!doc || doc.dataset.cfBound) return;
        doc.dataset.cfBound = "1";
        bindDocument(doc, frame);
      } catch (e) {}
    });
  }
  window.cursorFollow = { refresh: attachFrames };
  window.addEventListener("load", attachFrames);
  document.addEventListener("DOMContentLoaded", attachFrames);

  function tick() {
    state.gx = lerp(state.gx, state.mx, 0.055);
    state.gy = lerp(state.gy, state.my, 0.055);
    state.rx = lerp(state.rx, state.mx, 0.16);
    state.ry = lerp(state.ry, state.my, 0.16);
    state.dx = lerp(state.dx, state.mx, 0.42);
    state.dy = lerp(state.dy, state.my, 0.42);
    state.scale = lerp(state.scale, state.targetScale, 0.15);

    glow.style.transform = `translate3d(${state.gx}px, ${state.gy}px, 0) translate(-50%, -50%)`;
    ring.style.transform = `translate3d(${state.rx}px, ${state.ry}px, 0) translate(-50%, -50%) scale(${state.scale})`;
    dot.style.transform = `translate3d(${state.dx}px, ${state.dy}px, 0) translate(-50%, -50%)`;

    let leaderX = state.dx;
    let leaderY = state.dy;
    trails.forEach((t) => {
      t.x = lerp(t.x, leaderX, 0.32);
      t.y = lerp(t.y, leaderY, 0.32);
      t.el.style.transform = `translate3d(${t.x}px, ${t.y}px, 0) translate(-50%, -50%)`;
      leaderX = t.x;
      leaderY = t.y;
    });

    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
