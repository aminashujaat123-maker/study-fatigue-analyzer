document.addEventListener("DOMContentLoaded", function () {
  var goalMinutes = parseInt(
    localStorage.getItem("daily_goal_minutes") || "30",
    10,
  );

  fetch("/api/daily_totals")
    .then(function (res) {
      return res.json();
    })
    .then(function (data) {
      renderStreak(data, goalMinutes);
    })
    .catch(function (err) {
      console.log("Failed to load streak data:", err);
    });

  // =====================================
  // Local Date Helpers
  // (avoid UTC shift issues from toISOString)
  // =====================================

  function toDateStr(d) {
    var year = d.getFullYear();
    var month = String(d.getMonth() + 1).padStart(2, "0");
    var day = String(d.getDate()).padStart(2, "0");

    return year + "-" + month + "-" + day;
  }

  // =====================================
  // Main Render Logic
  // =====================================

  function renderStreak(data, goalMinutes) {
    var goalSeconds = goalMinutes * 60;

    var metDatesSet = {};

    data.forEach(function (entry) {
      if (entry.total_seconds >= goalSeconds) {
        metDatesSet[entry.date] = true;
      }
    });

    var metDates = Object.keys(metDatesSet).sort();

    // ==========================
    // Longest Streak
    // ==========================

    var longestStreak = 0;
    var currentRun = 0;
    var prevDate = null;

    metDates.forEach(function (dateStr) {
      var d = new Date(dateStr + "T00:00:00");

      if (prevDate !== null) {
        var diffDays = Math.round((d - prevDate) / (1000 * 60 * 60 * 24));

        currentRun = diffDays === 1 ? currentRun + 1 : 1;
      } else {
        currentRun = 1;
      }

      longestStreak = Math.max(longestStreak, currentRun);
      prevDate = d;
    });

    // ==========================
    // Current Streak
    // ==========================

    var today = new Date();
    today.setHours(0, 0, 0, 0);

    var checkDate = new Date(today);

    if (!metDatesSet[toDateStr(today)]) {
      checkDate.setDate(checkDate.getDate() - 1);
    }

    var currentStreak = 0;

    while (metDatesSet[toDateStr(checkDate)]) {
      currentStreak += 1;
      checkDate.setDate(checkDate.getDate() - 1);
    }

    // ==========================
    // Today's Progress
    // ==========================

    var todayStr = toDateStr(today);

    var todayEntry = data.find(function (e) {
      return e.date === todayStr;
    });

    var todaySeconds = todayEntry ? todayEntry.total_seconds : 0;
    var todayMinutes = Math.round(todaySeconds / 60);

    // ==========================
    // Update DOM
    // ==========================

    setText("streak-current", currentStreak);
    setText("streak-longest", longestStreak);
    setText(
      "streak-today-progress",
      todayMinutes + " / " + goalMinutes + " min",
    );

    var progressBar = document.getElementById("streak-progress-bar");

    if (progressBar) {
      var pct = Math.min(100, Math.round((todaySeconds / goalSeconds) * 100));

      progressBar.style.width = pct + "%";
    }
  }

  function setText(id, value) {
    var el = document.getElementById(id);

    if (el) {
      el.textContent = value;
    }
  }
});
