(function () {
  var PLAYER = "X";
  var AI = "O";

  var board = ["", "", "", "", "", "", "", "", ""];
  var gameActive = true;

  var boardEl = document.getElementById("game-board");
  var statusEl = document.getElementById("game-status");
  var gameBtn = document.getElementById("game-btn");
  var overlay = document.getElementById("game-modal-overlay");
  var closeBtn = document.getElementById("game-close-btn");
  var playAgainBtn = document.getElementById("game-play-again-btn");

  var WIN_LINES = [
    [0, 1, 2],
    [3, 4, 5],
    [6, 7, 8],
    [0, 3, 6],
    [1, 4, 7],
    [2, 5, 8],
    [0, 4, 8],
    [2, 4, 6],
  ];

  // =====================================
  // Render Board
  // =====================================

  function renderBoard() {
    boardEl.innerHTML = "";

    board.forEach(function (value, index) {
      var cell = document.createElement("button");
      cell.className = "game-cell" + (value === "O" ? " o-mark" : "");
      cell.textContent = value;
      cell.disabled = value !== "" || !gameActive;

      cell.addEventListener("click", function () {
        handlePlayerMove(index);
      });

      boardEl.appendChild(cell);
    });
  }

  // =====================================
  // Win / Draw Check
  // =====================================

  function checkWinner(b) {
    for (var i = 0; i < WIN_LINES.length; i++) {
      var line = WIN_LINES[i];

      if (
        b[line[0]] &&
        b[line[0]] === b[line[1]] &&
        b[line[1]] === b[line[2]]
      ) {
        return b[line[0]];
      }
    }

    if (
      b.every(function (cell) {
        return cell !== "";
      })
    ) {
      return "draw";
    }

    return null;
  }

  // =====================================
  // Player Move
  // =====================================

  function handlePlayerMove(index) {
    if (!gameActive || board[index] !== "") return;

    board[index] = PLAYER;
    renderBoard();

    var result = checkWinner(board);

    if (result) {
      finishGame(result);
      return;
    }

    statusEl.textContent = "AI is thinking...";

    setTimeout(aiMove, 500);
  }

  // =====================================
  // AI Move (win > block > center > corner > random)
  // =====================================

  function aiMove() {
    if (!gameActive) return;

    var move = findWinningMove(AI);

    if (move === -1) {
      move = findWinningMove(PLAYER);
    }

    if (move === -1 && board[4] === "") {
      move = 4;
    }

    if (move === -1) {
      var corners = [0, 2, 6, 8].filter(function (i) {
        return board[i] === "";
      });
      if (corners.length > 0) {
        move = corners[Math.floor(Math.random() * corners.length)];
      }
    }

    if (move === -1) {
      var empty = board
        .map(function (v, i) {
          return v === "" ? i : -1;
        })
        .filter(function (i) {
          return i !== -1;
        });
      move = empty[Math.floor(Math.random() * empty.length)];
    }

    board[move] = AI;
    renderBoard();

    var result = checkWinner(board);

    if (result) {
      finishGame(result);
    } else {
      statusEl.textContent = "Your turn (X)";
    }
  }

  function findWinningMove(mark) {
    for (var i = 0; i < WIN_LINES.length; i++) {
      var line = WIN_LINES[i];
      var values = [board[line[0]], board[line[1]], board[line[2]]];

      var markCount = values.filter(function (v) {
        return v === mark;
      }).length;
      var emptyCount = values.filter(function (v) {
        return v === "";
      }).length;

      if (markCount === 2 && emptyCount === 1) {
        var emptyIndex = line[values.indexOf("")];
        return emptyIndex;
      }
    }

    return -1;
  }

  // =====================================
  // Finish Game
  // =====================================

  function finishGame(result) {
    gameActive = false;
    renderBoard();

    if (result === "draw") {
      statusEl.textContent = "It's a draw! 🤝";
    } else if (result === PLAYER) {
      statusEl.textContent = "You win! 🎉 Nice, feeling refreshed?";
    } else {
      statusEl.textContent = "AI wins this one. Try again?";
    }
  }

  // =====================================
  // Reset
  // =====================================

  function resetGame() {
    board = ["", "", "", "", "", "", "", "", ""];
    gameActive = true;
    statusEl.textContent = "Your turn (X)";

    renderBoard();
  }

  // =====================================
  // Modal Open / Close
  // =====================================

  function openModal() {
    overlay.classList.add("show");
    resetGame();
  }

  function closeModal() {
    overlay.classList.remove("show");
  }

  gameBtn.addEventListener("click", openModal);
  closeBtn.addEventListener("click", closeModal);
  playAgainBtn.addEventListener("click", resetGame);

  overlay.addEventListener("click", function (e) {
    if (e.target === overlay) {
      closeModal();
    }
  });

  // =====================================
  // Expose pulse toggle for monitoring-alerts.js
  // =====================================

  window.setGameButtonPulse = function (isHighFatigue) {
    if (isHighFatigue) {
      gameBtn.classList.add("pulse");
    } else {
      gameBtn.classList.remove("pulse");
    }
  };

  renderBoard();
})();
