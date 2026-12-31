document.documentElement.classList.add("js");

const WORKS = {
  static: {
    no: "NO. 01",
    name: "ORDRE · 秩序构成",
    src: "works/static/index.html",
    tip: "p5.js 静态作品 · 380 × 570"
  },
  dynamic: {
    no: "NO. 02",
    name: "DYNAMIC COMPOSITION · 动态几何构成",
    src: "works/dynamic/index.html",
    tip: "p5.js 动态作品 · 约 9 秒自动展开后定格"
  },
  mossbound: {
    no: "NO. 03",
    name: "THE MOSSBOUND TRIAL · 苔缚试炼",
    src: "works/mossbound/index.html",
    tip: "← → / A D 移动 · SPACE 二段跳 · SHIFT 冲刺 · R 重来"
  }
};

const viewer = document.getElementById("viewer");
const viewerFrame = document.getElementById("viewerFrame");
const viewerLoading = document.getElementById("viewerLoading");
const viewerNo = document.getElementById("viewerNo");
const viewerName = document.getElementById("viewerName");
const viewerTip = document.getElementById("viewerTip");
const viewerNewTab = document.getElementById("viewerNewTab");

function openWork(id) {
  const work = WORKS[id];
  if (!work) return;
  viewerNo.textContent = work.no;
  viewerName.textContent = work.name;
  viewerTip.textContent = work.tip;
  viewerNewTab.href = work.src;
  viewerLoading.classList.remove("is-done");
  viewer.hidden = false;
  document.body.style.overflow = "hidden";
  viewerFrame.onload = () => {
    viewerLoading.classList.add("is-done");
    if (window.cursorFollow) window.cursorFollow.refresh();
  };
  viewerFrame.src = work.src;
}

function closeViewer() {
  if (viewer.hidden) return;
  viewer.hidden = true;
  document.body.style.overflow = "";
  viewerFrame.onload = null;
  viewerFrame.src = "about:blank";
}

document.querySelectorAll("[data-open]").forEach((btn) => {
  btn.addEventListener("click", () => openWork(btn.dataset.open));
});
document.getElementById("viewerBack").addEventListener("click", closeViewer);
document.getElementById("viewerClose").addEventListener("click", closeViewer);
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") closeViewer();
});

// 缩略图懒加载 / 淡入 / 导航高亮
const thumbs = document.querySelectorAll(".exhibit-thumb[data-src]");
if ("IntersectionObserver" in window) {
  const thumbObserver = new IntersectionObserver((entries, obs) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      const el = entry.target;
      el.src = el.dataset.src;
      el.removeAttribute("data-src");
      obs.unobserve(el);
    });
  }, { rootMargin: "200px" });
  thumbs.forEach((el) => thumbObserver.observe(el));

  const revealObserver = new IntersectionObserver((entries, obs) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add("in");
      obs.unobserve(entry.target);
    });
  }, { threshold: 0.1 });
  document.querySelectorAll(".reveal").forEach((el) => revealObserver.observe(el));

  const navLinks = document.querySelectorAll(".nav-link");
  const sectionObserver = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      const id = entry.target.id;
      navLinks.forEach((link) => {
        link.classList.toggle("is-active", link.getAttribute("href") === "#" + id);
      });
    });
  }, { rootMargin: "-30% 0px -60% 0px" });
  ["home", "exhibits", "about"].forEach((id) => {
    const el = document.getElementById(id);
    if (el) sectionObserver.observe(el);
  });
} else {
  thumbs.forEach((el) => { el.src = el.dataset.src; });
  document.querySelectorAll(".reveal").forEach((el) => el.classList.add("in"));
}

// ---------- Hero 实时生成艺术画布 ----------
(function initGenerativeCanvas() {
  const canvas = document.getElementById("generativeCanvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const W = canvas.width;
  const H = canvas.height;
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const pointer = { x: W * 0.5, y: H * 0.5, active: false };
  canvas.addEventListener("mousemove", (e) => {
    const rect = canvas.getBoundingClientRect();
    pointer.x = ((e.clientX - rect.left) / rect.width) * W;
    pointer.y = ((e.clientY - rect.top) / rect.height) * H;
    pointer.active = true;
  });
  canvas.addEventListener("mouseleave", () => { pointer.active = false; });

  const fireflies = Array.from({ length: 22 }, (_, i) => ({
    x: (i * 97 % W),
    y: (i * 61 % H),
    r: 0.8 + (i % 3) * 0.6,
    speed: 0.12 + (i % 5) * 0.04,
    phase: i * 0.9
  }));

  function draw(time) {
    const t = time * 0.001;
    const px = pointer.active ? pointer.x : W * 0.5 + Math.sin(t * 0.4) * 40;
    const py = pointer.active ? pointer.y : H * 0.5 + Math.cos(t * 0.32) * 26;
    const nx = (px / W - 0.5) * 2;
    const ny = (py / H - 0.5) * 2;

    // 底色
    ctx.fillStyle = "#101915";
    ctx.fillRect(0, 0, W, H);

    // 网格
    ctx.strokeStyle = "rgba(232, 238, 226, 0.06)";
    ctx.lineWidth = 1;
    for (let x = 40; x < W; x += 40) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
    }
    for (let y = 40; y < H; y += 40) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
    }

    // 左侧深色带（随指针轻微位移）
    ctx.fillStyle = "#1b2a24";
    ctx.fillRect(0, 0, 62 + nx * 6, H);

    // 主同心圆系统
    const cx = W * 0.48 + nx * 26;
    const cy = H * 0.5 + ny * 18;
    const breath = Math.sin(t * 1.1) * 8;
    ctx.fillStyle = "#324a60";
    ctx.beginPath(); ctx.arc(cx, cy, 96 + breath, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#101915";
    ctx.beginPath(); ctx.arc(cx, cy, 62 + breath * 0.6, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#e25a45";
    ctx.beginPath(); ctx.arc(cx, cy, 22 + Math.sin(t * 1.6) * 4, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#9cdd6b";
    ctx.beginPath(); ctx.arc(cx, cy, 7, 0, Math.PI * 2); ctx.fill();

    // 右侧砖红色块
    ctx.fillStyle = "#c24839";
    ctx.fillRect(W * 0.72 + nx * 10, 44, 46, 150);
    ctx.fillStyle = "rgba(238, 241, 231, 0.85)";
    ctx.fillRect(W * 0.72 + 46 + nx * 10, 44, 46, 150);

    // 横向节奏条
    for (let i = 0; i < 5; i++) {
      const w = 110 + Math.sin(t * 1.3 - i * 0.6) * 60;
      ctx.fillStyle = i % 2 === 0 ? "#4c7896" : "#6b7d5f";
      ctx.fillRect(W * 0.2, H * 0.68 + i * 22, Math.max(20, w), 9);
    }

    // 竖向扫描线
    const scanX = ((t * 55) % (W + 120)) - 60;
    ctx.strokeStyle = "rgba(156, 221, 107, 0.5)";
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(scanX, 0); ctx.lineTo(scanX, H); ctx.stroke();

    // 萤火微粒
    fireflies.forEach((f) => {
      const y = (f.y - t * f.speed * 28 + H) % H;
      const x = f.x + Math.sin(t * 0.7 + f.phase) * 8;
      ctx.fillStyle = `rgba(156, 221, 107, ${0.25 + 0.35 * (0.5 + 0.5 * Math.sin(t * 2 + f.phase))})`;
      ctx.beginPath(); ctx.arc(x, y, f.r, 0, Math.PI * 2); ctx.fill();
    });

    // 角标
    ctx.fillStyle = "rgba(238, 241, 231, 0.55)";
    ctx.font = "10px Consolas, monospace";
    ctx.fillText("ORDRE / MOTION / MOSSBOUND", 78 + nx * 6, 30);
    ctx.fillText("LUO ZHIGAO · 2026", W - 150, H - 18);

    if (!reduceMotion) requestAnimationFrame(draw);
  }

  requestAnimationFrame(draw);
})();
