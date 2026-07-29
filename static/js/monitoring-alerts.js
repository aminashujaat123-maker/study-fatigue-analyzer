(function () {
  var POLL_INTERVAL_MS = 4000;
  var ALERT_COOLDOWN_MS = 60000;

  var lastAlertTime = 0;
  var breakTimer = null;

  // =====================================
  // Read Saved Preferences
  // =====================================

  function getPrefs() {
    return {
      sound: localStorage.getItem("notif_sound") === "on",
      popup: localStorage.getItem("notif_popup") === "on",
      breakMinutes: parseInt(
        localStorage.getItem("notif_break_minutes") || "0",
        10,
      ),
    };
  }

  // =====================================
  // Play Beep (Web Audio API, no file needed)
  // =====================================

  function playBeep() {
    try {
      var ctx = new (window.AudioContext || window.webkitAudioContext)();
      var oscillator = ctx.createOscillator();
      var gain = ctx.createGain();

      oscillator.type = "sine";
      oscillator.frequency.value = 880;

      oscillator.connect(gain);
      gain.connect(ctx.destination);

      gain.gain.setValueAtTime(0.2, ctx.currentTime);

      oscillator.start();
      oscillator.stop(ctx.currentTime + 0.4);
    } catch (e) {
      console.log("Sound alert failed:", e);
    }
  }

  // =====================================
  // Show Popup
  // =====================================

  function showPopup(message, type) {
    var popup = document.getElementById("notification-popup");

    if (!popup) return;

    popup.textContent = message;
    popup.className = "notification-popup show " + (type || "");

    setTimeout(function () {
      popup.classList.remove("show");
    }, 6000);
  }

  // =====================================
  // Poll Monitoring Status
  // =====================================

  function pollStatus() {
    fetch("/monitoring/status")
      .then(function (res) {
        return res.json();
      })
      .then(function (data) {
        var statusText = document.getElementById("status-text");

        if (statusText) {
          statusText.textContent =
            "Fatigue: " +
            data.fatigue_score +
            "% | " +
            "Level: " +
            data.fatigue_level +
            " | " +
            "Blinks: " +
            data.blink_count +
            " | " +
            "Yawns: " +
            data.yawn_count;
        }

        var prefs = getPrefs();

        if (data.fatigue_level === "HIGH") {
          var now = Date.now();

          if (now - lastAlertTime > ALERT_COOLDOWN_MS) {
            lastAlertTime = now;

            if (prefs.sound) {
              playBeep();
            }

            if (prefs.popup) {
              showPopup(
                "⚠ High Fatigue Detected: " + data.recommendation,
                "warning",
              );
            }
          }
        }
      })
      .catch(function (err) {
        console.log("Status fetch failed:", err);
      });
  }

  // =====================================
  // Break Reminder Timer
  // =====================================

  function setupBreakReminder() {
    var prefs = getPrefs();

    if (breakTimer) {
      clearInterval(breakTimer);
      breakTimer = null;
    }

    if (prefs.breakMinutes > 0) {
      breakTimer = setInterval(
        function () {
          showPopup(
            "⏰ Time for a short break! You've been studying for " +
              prefs.breakMinutes +
              " minutes.",
            "info",
          );

          if (prefs.sound) {
            playBeep();
          }
        },
        prefs.breakMinutes * 60 * 1000,
      );
    }
  }

  // =====================================
  // Init
  // =====================================

  document.addEventListener("DOMContentLoaded", function () {
    setupBreakReminder();

    setInterval(pollStatus, POLL_INTERVAL_MS);

    pollStatus();
  });
})();
