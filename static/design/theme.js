const root = document.documentElement;
try {
  if (localStorage.getItem("pref-theme") === "dark") root.dataset.theme = "dark";
} catch {}
document.addEventListener("DOMContentLoaded", () => {
  document.querySelector(".theme")?.addEventListener("click", () => {
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    try { localStorage.setItem("pref-theme",root.dataset.theme); } catch {}
  });
});
