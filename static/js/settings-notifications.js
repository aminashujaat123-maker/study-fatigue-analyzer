document.addEventListener("DOMContentLoaded", function () {
  var soundCheckbox = document.getElementById("notif-sound");
  var popupCheckbox = document.getElementById("notif-popup");
  var breakSelect = document.getElementById("notif-break");

  // =====================================
  // Load Saved Preferences
  // =====================================

  if (soundCheckbox) {
    soundCheckbox.checked = localStorage.getItem("notif_sound") === "on";
  }

  if (popupCheckbox) {
    popupCheckbox.checked = localStorage.getItem("notif_popup") === "on";
  }

  if (breakSelect) {
    breakSelect.value = localStorage.getItem("notif_break_minutes") || "0";
  }

  // =====================================
  // Save On Change
  // =====================================

  if (soundCheckbox) {
    soundCheckbox.addEventListener("change", function () {
      localStorage.setItem("notif_sound", soundCheckbox.checked ? "on" : "off");
    });
  }

  if (popupCheckbox) {
    popupCheckbox.addEventListener("change", function () {
      localStorage.setItem("notif_popup", popupCheckbox.checked ? "on" : "off");
    });
  }

  if (breakSelect) {
    breakSelect.addEventListener("change", function () {
      localStorage.setItem("notif_break_minutes", breakSelect.value);
    });
  }
});
