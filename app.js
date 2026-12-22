/* NIK MASOO — the screen and the eight stories.
   One audio element. Press play on a cover: the machine reads, the line lights up. */

(function () {
  "use strict";

  var STORIES = window.NIKMASOO_STORIES || [];
  var audio   = document.getElementById("player");
  var screenEl= document.getElementById("screen");
  var nowEl   = document.getElementById("now");
  var clockEl = document.getElementById("clock");
  var rack    = document.getElementById("rack");

  var ui = [];          // per story: {play, cover}
  var lineNodes = [];
  var active = -1;
  var curIdx = -1;
  var ready = {};       // per story: audio file exists?

  function el(tag, cls, txt) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (txt != null) e.textContent = txt;
    return e;
  }

  function fmt(s) {
    if (!isFinite(s) || s < 0) s = 0;
    var m = Math.floor(s / 60), x = Math.floor(s % 60);
    return (m < 10 ? "0" : "") + m + ":" + (x < 10 ? "0" : "") + x;
  }

  /* ---------- the rack ---------- */

  STORIES.forEach(function (st, i) {
    var card = el("div", "card");

    var cover = el("button", "cover");
    cover.type = "button";
    cover.setAttribute("aria-label", "Play Story " + st.id + " — " + st.name);
    cover.appendChild(el("span", "cov-id", "STORY " + st.id));
    cover.appendChild(el("span", "cov-name", st.name));
    cover.appendChild(el("span", "cov-mark", "▶"));
    card.appendChild(cover);

    var under = el("div", "under");
    var play  = el("button", "play", "▶ play");
    play.type = "button";
    under.appendChild(play);

    var read = el("a", "read", "text");
    read.href = "story-" + st.id + ".html";
    under.appendChild(read);

    card.appendChild(under);
    rack.appendChild(card);

    ui[i] = { play: play, cover: cover };
    cover.addEventListener("click", function () { toggle(i); });
    play.addEventListener("click", function () { toggle(i); });
  });

  /* ---------- the screen ---------- */

  function idleScreen() {
    screenEl.textContent = "";
    var p = el("div", "ln idle", "the machine is idle. choose a story below.");
    screenEl.appendChild(p);
    lineNodes = [];
    active = -1;
  }

  function render(i) {
    var st = STORIES[i];
    screenEl.textContent = "";
    lineNodes = st.lines.map(function (l) {
      var d = el("div", "ln" + (l.c ? " " + l.c : ""), l.t || "\u00a0");
      screenEl.appendChild(d);
      return d;
    });
    active = -1;
    screenEl.scrollTop = 0;
  }

  function setActive(k) {
    if (k === active) return;
    if (active >= 0 && lineNodes[active]) lineNodes[active].classList.remove("cur");
    active = k;
    if (k >= 0 && lineNodes[k]) {
      lineNodes[k].classList.add("cur");
      lineNodes[k].scrollIntoView({ block: "center", behavior: "smooth" });
    }
  }

  function progress(k) {
    if (!lineNodes.length) return;
    if (k >= STORIES[curIdx].lines.length) k = STORIES[curIdx].lines.length - 1;
    setActive(k);
  }

  /* ---------- buttons ---------- */

  function paint() {
    ui.forEach(function (u, i) {
      var playing = (i === curIdx) && !audio.paused && !audio.ended;
      u.play.textContent = playing ? "❚❚ pause" : "▶ play";
      u.play.classList.toggle("on", playing);
      u.cover.classList.toggle("dead", ready[i] === false);
      u.play.classList.toggle("dead", ready[i] === false);
    });
  }

  /* ---------- transport ---------- */

  function toggle(i) {
    if (curIdx === i && !audio.paused) { audio.pause(); return; }
    if (curIdx === i && audio.src) {
      audio.play().catch(function () { noSignal(i); });
      return;
    }
    load(i, true);
  }

  function load(i, play) {
    var st = STORIES[i];
    curIdx = i;
    render(i);
    audio.src = "audio/story-" + st.id + ".mp3";
    nowEl.textContent = "STORY " + st.id + " · " + st.name;
    nowEl.classList.remove("dead");
    clockEl.textContent = "00:00 / 00:00";
    if (play) audio.play().catch(function () { noSignal(i); });
    paint();
  }

  function noSignal(i) {
    if (i > -1) { ready[i] = false; }
    nowEl.textContent = "no signal · audio not published";
    nowEl.classList.add("dead");
    clockEl.textContent = "00:00 / 00:00";
    setActive(-1);
    paint();
  }

  audio.addEventListener("play",  paint);
  audio.addEventListener("pause", paint);
  audio.addEventListener("ended", function () { paint(); });

  audio.addEventListener("loadedmetadata", function () {
    if (curIdx > -1) ready[curIdx] = true;
    clockEl.textContent = "00:00 / " + fmt(audio.duration);
    paint();
  });

  audio.addEventListener("timeupdate", function () {
    if (curIdx < 0) return;
    var d = audio.duration;
    if (!isFinite(d) || d <= 0) return;
    clockEl.textContent = fmt(audio.currentTime) + " / " + fmt(d);
    var n = STORIES[curIdx].lines.length;
    progress(Math.min(n - 1, Math.floor((audio.currentTime / d) * n)));
  });

  audio.addEventListener("error", function () {
    if (curIdx > -1) noSignal(curIdx);
  });

  document.addEventListener("keydown", function (e) {
    if (e.code !== "Space") return;
    if (/^(INPUT|TEXTAREA|BUTTON|A)$/.test(e.target.tagName)) return;
    e.preventDefault();
    toggle(curIdx > -1 ? curIdx : 0);
  });

  /* ---------- which audio files exist ---------- */

  function probe() {
    if (location.protocol === "file:") return;      // no HEAD on file://
    STORIES.forEach(function (st, i) {
      fetch("audio/story-" + st.id + ".mp3", { method: "HEAD" })
        .then(function (r) { ready[i] = r.ok; })
        .catch(function () { ready[i] = false; })
        .then(paint);
    });
  }

  idleScreen();
  paint();
  probe();
})();
