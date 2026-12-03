(function () {
  const root = document.documentElement;
  const bookSlug = document.body.dataset.bookSlug || "default";
  const defaultTitle = document.body.dataset.bookTitle || document.title;
  const defaultTheme = root.getAttribute("data-theme") || "underdark";

  const sidebar = document.getElementById("sidebar");
  const backdrop = document.getElementById("sidebarBackdrop");
  const tocToggle = document.getElementById("tocToggle");
  const tocClose = document.getElementById("tocClose");
  const themeBtn = document.getElementById("themeBtn");
  const fontInc = document.getElementById("fontInc");
  const fontDec = document.getElementById("fontDec");
  const progressBar = document.getElementById("progressBar");
  const currentChapterLabel = document.getElementById("currentChapterLabel");
  const tocLinks = Array.from(document.querySelectorAll(".toc-link"));
  const sections = Array.from(document.querySelectorAll("article.ebook-section, #cover, #glossary"));

  const themes = [
    { id: "underdark", label: "🌙 Tối" },
    { id: "sepia", label: "📜 Giấy cổ" },
    { id: "light", label: "☀️ Sáng" }
  ];

  const savedTheme = localStorage.getItem("ebook_theme") || defaultTheme;
  let themeIdx = Math.max(0, themes.findIndex(t => t.id === savedTheme));
  let fontSize = parseInt(localStorage.getItem("ebook_fontsize") || "19", 10);
  fontSize = Math.min(26, Math.max(15, isNaN(fontSize) ? 19 : fontSize));

  function applyTheme() {
    const t = themes[themeIdx];
    root.setAttribute("data-theme", t.id);
    if (themeBtn) themeBtn.textContent = t.label;
    localStorage.setItem("ebook_theme", t.id);
  }

  function applyFontSize() {
    root.style.setProperty("--font-size", fontSize + "px");
    localStorage.setItem("ebook_fontsize", String(fontSize));
  }

  applyTheme();
  applyFontSize();

  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      themeIdx = (themeIdx + 1) % themes.length;
      applyTheme();
    });
  }

  if (fontInc) {
    fontInc.addEventListener("click", () => {
      fontSize = Math.min(26, fontSize + 1);
      applyFontSize();
    });
  }

  if (fontDec) {
    fontDec.addEventListener("click", () => {
      fontSize = Math.max(15, fontSize - 1);
      applyFontSize();
    });
  }

  function openSidebar() {
    sidebar.classList.add("open");
    backdrop.classList.add("open");
  }
  function closeSidebar() {
    sidebar.classList.remove("open");
    backdrop.classList.remove("open");
  }

  if (tocToggle) {
    tocToggle.addEventListener("click", () => {
      sidebar.classList.contains("open") ? closeSidebar() : openSidebar();
    });
  }
  if (tocClose) tocClose.addEventListener("click", closeSidebar);
  if (backdrop) backdrop.addEventListener("click", closeSidebar);
  tocLinks.forEach(link => link.addEventListener("click", closeSidebar));

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeSidebar();
    if ((e.key === "m" || e.key === "M") && !e.ctrlKey && !e.metaKey && !e.altKey) {
      sidebar.classList.contains("open") ? closeSidebar() : openSidebar();
    }
  });

  const scrollKey = "ebook_scroll_" + bookSlug;
  let saveTimer = null;

  function updateScrollUI() {
    const scrollTop = window.scrollY;
    const docHeight = document.documentElement.scrollHeight - window.innerHeight;
    const pct = docHeight > 0 ? Math.min(100, Math.max(0, (scrollTop / docHeight) * 100)) : 0;
    if (progressBar) progressBar.style.width = pct.toFixed(2) + "%";

    let activeId = "cover";
    let activeTitle = defaultTitle;
    for (const sec of sections) {
      const rect = sec.getBoundingClientRect();
      if (rect.top <= 140) {
        activeId = sec.id;
        activeTitle =
          sec.getAttribute("data-title") ||
          (sec.id === "glossary" ? "Phụ Lục: Thuật Ngữ" : defaultTitle);
      }
    }
    if (currentChapterLabel) currentChapterLabel.textContent = activeTitle;
    tocLinks.forEach(link => {
      link.classList.toggle("active", link.dataset.target === activeId);
    });

    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => {
      localStorage.setItem(scrollKey, String(Math.round(scrollTop)));
    }, 250);
  }

  window.addEventListener("scroll", updateScrollUI, { passive: true });
  updateScrollUI();

  if (!window.location.hash) {
    const saved = parseInt(localStorage.getItem(scrollKey) || "0", 10);
    if (saved > 120) {
      window.scrollTo({ top: saved, behavior: "instant" });
    }
  }
})();
