(function () {
  // =====================================
  // Elements
  // =====================================

  var modeLabel = document.getElementById("pomodoro-mode-label");
  var timeDisplay = document.getElementById("pomodoro-time-display");
  var ringProgress = document.getElementById("pomodoro-ring-progress");
  var cycleCountEl = document.getElementById("pomodoro-cycle-count");

  var startBtn = document.getElementById("pomodoro-start-btn");
  var pauseBtn = document.getElementById("pomodoro-pause-btn");
  var resetBtn = document.getElementById("pomodoro-reset-btn");

  var focusInput = document.getElementById("pomodoro-focus-minutes");
  var breakInput = document.getElementById("pomodoro-break-minutes");

  var card = document.querySelector(".pomodoro-card");

  // =====================================
  // Ring Setup
  // =====================================

  var CIRCUMFERENCE = 2 * Math.PI * 90;
  ringProgress.style.strokeDasharray = CIRCUMFERENCE;
  ringProgress.style.strokeDashoffset = 0;

  // =====================================
  // State
  // =====================================

  var mode = "focus"; // "focus" | "break"
  var totalSeconds = 25 * 60;
  var remainingSeconds = totalSeconds;
  var timerInterval = null;
  var running = false;

  // =====================================
  // Load Saved Settings
  // =====================================

  function loadSettings() {
    var savedFocus = parseInt(
      localStorage.getItem("pomodoro_focus_minutes") || "25",
      10,
    );
    var savedBreak = parseInt(
      localStorage.getItem("pomodoro_break_minutes") || "5",
      10,
    );

    focusInput.value = savedFocus;
    breakInput.value = savedBreak;

    return { focus: savedFocus, brk: savedBreak };
  }

  // =====================================
  // Cycle Count (resets daily)
  // =====================================

  function getTodayStr() {
    var d = new Date();
    var year = d.getFullYear();
    var month = String(d.getMonth() + 1).padStart(2, "0");
    var day = String(d.getDate()).padStart(2, "0");

    return year + "-" + month + "-" + day;
  }

  function loadCycleCount() {
    var storedDate = localStorage.getItem("pomodoro_cycle_date");
    var today = getTodayStr();

    if (storedDate !== today) {
      localStorage.setItem("pomodoro_cycle_date", today);
      localStorage.setItem("pomodoro_cycle_count", "0");
    }

    var count = parseInt(
      localStorage.getItem("pomodoro_cycle_count") || "0",
      10,
    );
    cycleCountEl.textContent = count;
  }

  function incrementCycleCount() {
    var count = parseInt(
      localStorage.getItem("pomodoro_cycle_count") || "0",
      10,
    );
    count += 1;

    localStorage.setItem("pomodoro_cycle_count", count);
    localStorage.setItem("pomodoro_cycle_date", getTodayStr());

    cycleCountEl.textContent = count;
  }

  // =====================================
  // Beep Sound
  // =====================================

  function playBeep() {
    try {
      var ctx = new (window.AudioContext || window.webkitAudioContext)();
      var oscillator = ctx.createOscillator();
      var gain = ctx.createGain();

      oscillator.type = "sine";
      oscillator.frequency.value = 660;

      oscillator.connect(gain);
      gain.connect(ctx.destination);

      gain.gain.setValueAtTime(0.25, ctx.currentTime);

      oscillator.start();
      oscillator.stop(ctx.currentTime + 0.5);
    } catch (e) {
      console.log("Beep failed:", e);
    }
  }

  // =====================================
  // Display Update
  // =====================================

  function updateDisplay() {
    var minutes = Math.floor(remainingSeconds / 60);
    var seconds = remainingSeconds % 60;

    timeDisplay.textContent =
      String(minutes).padStart(2, "0") + ":" + String(seconds).padStart(2, "0");

    var fractionElapsed = 1 - remainingSeconds / totalSeconds;
    ringProgress.style.strokeDashoffset = CIRCUMFERENCE * fractionElapsed;
  }

  function applyModeStyles() {
    if (mode === "focus") {
      modeLabel.textContent = "Focus Time";
      card.classList.remove("break-mode");
    } else {
      modeLabel.textContent = "Break Time";
      card.classList.add("break-mode");
    }
  }

  // =====================================
  // Mode Switching
  // =====================================

  function switchMode() {
    playBeep();

    if (mode === "focus") {
      incrementCycleCount();

      mode = "break";
      totalSeconds = parseInt(breakInput.value, 10) * 60;
    } else {
      mode = "focus";
      totalSeconds = parseInt(focusInput.value, 10) * 60;
    }

    remainingSeconds = totalSeconds;

    applyModeStyles();
    updateDisplay();
  }

  // =====================================
  // Timer Controls
  // =====================================

  function tick() {
    remainingSeconds -= 1;

    if (remainingSeconds < 0) {
      switchMode();
      return;
    }

    updateDisplay();
  }

  function startTimer() {
    if (running) return;

    running = true;

    startBtn.style.display = "none";
    pauseBtn.style.display = "inline-block";

    timerInterval = setInterval(tick, 1000);
  }

  function pauseTimer() {
    running = false;

    clearInterval(timerInterval);

    startBtn.style.display = "inline-block";
    pauseBtn.style.display = "none";
  }

  function resetTimer() {
    pauseTimer();

    var focusMinutes = parseInt(focusInput.value, 10) || 25;
    var breakMinutes = parseInt(breakInput.value, 10) || 5;

    localStorage.setItem("pomodoro_focus_minutes", focusMinutes);
    localStorage.setItem("pomodoro_break_minutes", breakMinutes);

    mode = "focus";
    totalSeconds = focusMinutes * 60;
    remainingSeconds = totalSeconds;

    applyModeStyles();
    updateDisplay();
  }

  // =====================================
  // Init
  // =====================================

  var settings = loadSettings();
  totalSeconds = settings.focus * 60;
  remainingSeconds = totalSeconds;

  loadCycleCount();
  applyModeStyles();
  updateDisplay();

  startBtn.addEventListener("click", startTimer);
  pauseBtn.addEventListener("click", pauseTimer);
  resetBtn.addEventListener("click", resetTimer);
})();
