(function () {
  var frames = JSON.parse(document.getElementById("replay-data").textContent);
  var index = 0;
  var timer = null;
  var STEP_MS = 1000;

  function el(id) {
    return document.getElementById(id);
  }

  function make(tag, className, text) {
    var node = document.createElement(tag);
    node.className = className || "";
    node.textContent = text || "";
    return node;
  }

  function cardNode(card) {
    return make("span", card.red ? "rs-card rs-red" : "rs-card", card.rank + card.suit);
  }

  function renderSeats(frame) {
    var seats = el("replay-seats");
    seats.replaceChildren();
    frame.seats.forEach(function (seat) {
      var box = make("div", "rs-seat");
      if (seat.folded) box.classList.add("folded");
      if (seat.bot_id === frame.actor) box.classList.add("acting");
      if (seat.winner) box.classList.add("winner");
      box.appendChild(make("b", "", seat.name + (seat.button ? " (D)" : "")));
      var hole = make("div");
      seat.cards.forEach(function (card) {
        hole.appendChild(cardNode(card));
      });
      box.appendChild(hole);
      box.appendChild(make("div", "", "Stack: " + seat.stack + (seat.bet ? " | Bet: " + seat.bet : "")));
      seats.appendChild(box);
    });
  }

  function renderBoard(frame) {
    var board = el("replay-board");
    board.replaceChildren();
    frame.board.forEach(function (card) {
      board.appendChild(cardNode(card));
    });
  }

  function renderLog() {
    var log = el("replay-log");
    log.replaceChildren();
    frames.slice(0, index + 1).forEach(function (frame, i) {
      var item = make("li", i === index ? "is-current" : "", frame.text);
      item.dataset.step = i;
      log.appendChild(item);
    });
    log.scrollTop = log.scrollHeight;
  }

  function render() {
    var frame = frames[index];
    el("replay-street").textContent = frame.street.charAt(0).toUpperCase() + frame.street.slice(1);
    el("replay-pot").textContent = frame.pot;
    el("replay-text").textContent = frame.text;
    el("replay-reason").textContent = frame.reason ? "Reason: " + frame.reason : "";
    el("replay-counter").textContent = "Step " + (index + 1) + " of " + frames.length;
    el("replay-progress").style.width = (frames.length > 1 ? (100 * index) / (frames.length - 1) : 100) + "%";
    renderBoard(frame);
    renderSeats(frame);
    renderLog();
  }

  function go(next) {
    index = Math.max(0, Math.min(frames.length - 1, next));
    render();
  }

  function stop() {
    if (timer) {
      clearInterval(timer);
      timer = null;
    }
    el("replay-play").textContent = "Play";
  }

  function step(next) {
    stop();
    go(next);
  }

  function play() {
    if (timer) {
      stop();
      return;
    }
    if (index >= frames.length - 1) go(0);
    el("replay-play").textContent = "Pause";
    timer = setInterval(function () {
      if (index >= frames.length - 1) {
        stop();
        return;
      }
      go(index + 1);
    }, STEP_MS);
  }

  el("replay-first").onclick = function () { step(0); };
  el("replay-prev").onclick = function () { step(index - 1); };
  el("replay-play").onclick = play;
  el("replay-next").onclick = function () { step(index + 1); };
  el("replay-last").onclick = function () { step(frames.length - 1); };
  el("replay-log").onclick = function (event) {
    if (event.target.dataset.step !== undefined) step(Number(event.target.dataset.step));
  };

  document.addEventListener("keydown", function (event) {
    if (event.target.tagName === "BUTTON" || event.target.tagName === "INPUT") return;
    var keys = {
      ArrowLeft: function () { step(index - 1); },
      ArrowRight: function () { step(index + 1); },
      Home: function () { step(0); },
      End: function () { step(frames.length - 1); },
      " ": play,
    };
    if (keys[event.key]) {
      event.preventDefault();
      keys[event.key]();
    }
  });

  render();
})();
