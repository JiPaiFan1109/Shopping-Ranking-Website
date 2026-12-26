(() => {
  const root = document.documentElement;
  try {
    if (localStorage.getItem("goodbuy-theme") === "dark") root.dataset.theme = "dark";
  } catch { /* Storage is optional. */ }

  document.addEventListener("DOMContentLoaded", () => {
    const button = document.getElementById("theme");
    const sync = () => button.setAttribute("aria-pressed", String(root.dataset.theme === "dark"));
    sync();
    button.addEventListener("click", () => {
      root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
      try { localStorage.setItem("goodbuy-theme", root.dataset.theme); } catch { /* session only */ }
      sync();
    });
    document.querySelectorAll("[data-filter]").forEach(select =>
      select.addEventListener("change", () => select.form.requestSubmit())
    );
    document.addEventListener("keydown", event => {
      if (event.key === "Escape") {
        document.querySelectorAll("details[open]").forEach(detail => {
          detail.open = false;
          detail.querySelector("summary").focus();
        });
      }
    });
    document.addEventListener("click", event => {
      document.querySelectorAll("details[open]").forEach(detail => {
        if (!detail.contains(event.target)) detail.open = false;
      });
    });
  });
})();
