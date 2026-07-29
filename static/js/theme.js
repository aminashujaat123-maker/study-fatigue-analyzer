document.addEventListener("DOMContentLoaded", function () {
  var toggleBtn = document.getElementById("theme-toggle");

  updateToggleIcon();

  if (toggleBtn) {
    toggleBtn.addEventListener("click", function () {
      document.body.classList.toggle("light-mode");

      var isLight = document.body.classList.contains("light-mode");

      localStorage.setItem("theme", isLight ? "light" : "dark");

      updateToggleIcon();
    });
  }

  function updateToggleIcon() {
    var btn = document.getElementById("theme-toggle");

    if (!btn) return;

    var isLight = document.body.classList.contains("light-mode");

    btn.textContent = isLight ? "☀️ Light" : "🌙 Dark";
  }
});
