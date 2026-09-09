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
        updateStatsPanel(data);

        var prefs = getPrefs();

        if (
          data.fatigue_level === "HIGH" ||
          data.fatigue_level === "CRITICAL"
        ) {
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
  // Update Side Stats Panel
  // =====================================

  function updateStatsPanel(data) {
    var banner = document.getElementById("calibration-banner");
    var calibrationTime = document.getElementById("calibration-time");

    if (banner) {
      if (!data.calibration_finished) {
        banner.style.display = "block";
        if (calibrationTime) {
          calibrationTime.textContent = data.remaining_time;
        }
      } else {
        banner.style.display = "none";
      }
    }

    setText("stat-ear", data.ear.toFixed(2));
    setText("stat-mar", data.mar.toFixed(2));
    setText("stat-blinks", data.blink_count);
    setText("stat-yawns", data.yawn_count);
    setText("stat-status", data.eye_status);
    setText("stat-closed", data.closure_time.toFixed(1) + "s");
    setText("stat-mouth", data.mouth_time.toFixed(1) + "s");
    setText("stat-fatigue", data.fatigue_score + "%");
    setText("stat-level", data.fatigue_level);
    setText("stat-recommendation", data.recommendation);

    var fatigueColor = "#4ade80";

    if (data.fatigue_score >= 60) {
      fatigueColor = "#f87171";
    } else if (data.fatigue_score >= 30) {
      fatigueColor = "#facc15";
    }

    setColor("stat-fatigue", fatigueColor);
    setColor("stat-level", fatigueColor);

    // Pulse the break-game button when fatigue is high
    if (typeof window.setGameButtonPulse === "function") {
      var isHigh =
        data.fatigue_level === "HIGH" || data.fatigue_level === "CRITICAL";

      window.setGameButtonPulse(isHigh);
    }
  }

  function setText(id, value) {
    var el = document.getElementById(id);
    if (el) {
      el.textContent = value;
    }
  }

  function setColor(id, color) {
    var el = document.getElementById(id);
    if (el) {
      el.style.color = color;
    }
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
