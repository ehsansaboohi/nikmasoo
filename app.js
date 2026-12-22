/* NIK MASOO — the screen and the eight stories.
   One audio element. Real line-sync: sync/sync-NN.json (built by sync_tool.py)
   carries the true start time of every line, measured from the same voice
   that reads the MP3. If a sync file is missing, the machine falls back to
   proportional timing. Space = play/pause, ←/→ = previous/next story. */

(function () {
  "use strict";

  var STORIES = window.NIKMASOO_STORIES || [];
  var audio    = document.getElementById("player");
  var screenEl = document.getElementById("screen");
  var nowEl    = document.getElementById("now");
  var clockEl  = document.getElementById("clock");
  var seekEl   = document.getElementById("seek");
  var prevEl   = document.getElementById("prev");
  var nextEl   = document.getElementById("next");
  var rack     = document.getElementById("rack");

  var ui = [];          // per story: {play, cover}
  var lineNodes = [];
  var active = -1;
  var curIdx = -1;
  var ready = {};       // per story: audio file exists?
  var starts = null;    // real line start times (s) for the loaded story
  var reduced = window.matchMedia
    && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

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

  /* ------------------------------ the rack ------------------------------ */

  STORIES.forEach(function (st, i) {
    var card = el("div", "card");

    var cover = el("button", "cover");
    cover.type = "button";
    cover.setAttribute("aria-label", "Play Story " + st.id + " — " + st.name);
    cover.appendChild(el("span", "cov-id", "# " + st.id));
    cover.appendChild(el("span", "cov-name", st.name));
    cover.appendChild(el("span", "cov-mark", "▸"));
    card.appendChild(cover);

    var under = el("div", "under");
    var play  = el("button", "play", "▸ run");
    play.type = "button";
    under.appendChild(play);

    var read = el("a", "read", "source");
    read.href = "story-" + st.id + ".html";
    under.appendChild(read);

    card.appendChild(under);
    rack.appendChild(card);

    ui[i] = { play: play, cover: cover };
    cover.addEventListener("click", function () { toggle(i); });
    play.addEventListener("click", function () { toggle(i); });
  });

  /* --------------------------- the screen ------------------------------- */

  function idleScreen() {
    screenEl.textContent = "";
    var p = el("div", "ln idle", ">>> machine is idle. run a story below.");
    screenEl.appendChild(p);
    lineNodes = [p];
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
      lineNodes[k].scrollIntoView({
        block: "center",
        behavior: reduced ? "auto" : "smooth"
      });
    }
  }

  /* ------------------------- real line sync ----------------------------- */

  function loadSync(i) {
    starts = null;
    fetch("sync/sync-" + STORIES[i].id + ".json")
      .then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (j) {
        if (curIdx === i && j && j.starts && j.starts.length ===
            STORIES[i].lines.length) {
          starts = j.starts;
          updateLine();
        }
      })
      .catch(function () { /* proportional fallback stays */ });
  }

  function lineAt(t) {
    if (starts) {                       // binary search on true timestamps
      var lo = 0, hi = starts.length - 1, k = 0;
      while (lo <= hi) {
        var mid = (lo + hi) >> 1;
        if (starts[mid] <= t) { k = mid; lo = mid + 1; }
        else hi = mid - 1;
      }
      return k;
    }
    if (curIdx < 0) return 0;           // fallback: proportional
    var n = STORIES[curIdx].lines.length;
    var d = audio.duration;
    if (!isFinite(d) || d <= 0) return 0;
    return Math.min(n - 1, Math.floor((t / d) * n));
  }

  function updateLine() {
    if (curIdx < 0 || audio.paused) return;
    setActive(lineAt(audio.currentTime));
  }

  /* ------------------------------ buttons ------------------------------- */

  function paint() {
    ui.forEach(function (u, i) {
      var playing = (i === curIdx) && !audio.paused && !audio.ended;
      u.play.textContent = playing ? "⏸ halt" : "▸ run";
      u.play.classList.toggle("on", playing);
      u.cover.classList.toggle("dead", ready[i] === false);
      u.play.classList.toggle("dead", ready[i] === false);
    });
  }

  /* ----------------------------- transport ------------------------------ */

  function toggle(i) {
    if (curIdx === i && !audio.paused) { audio.pause(); return; }
    if (curIdx === i && audio.src) {
      audio.play().catch(function () { noSignal(i); });
      return;
    }
    load(i, true);
  }

  function step(d) {
    var n = STORIES.length;
    var j = curIdx < 0 ? (d > 0 ? 0 : n - 1) : (curIdx + d + n) % n;
    load(j, true);
  }

  function load(i, play) {
    var st = STORIES[i];
    curIdx = i;
    render(i);
    loadSync(i);
    audio.src = "audio/story-" + st.id + ".mp3";
    nowEl.textContent = "story " + st.id + " · " + st.name;
    nowEl.classList.remove("dead");
    clockEl.textContent = "00:00 / 00:00";
    seekEl.value = 0;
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

  audio.addEventListener("ended", function () {
    paint();
    if (curIdx < 0) return;
    var eof = el("div", "ln eof", "EOF.");
    screenEl.appendChild(eof);
    lineNodes.push(eof);
    setActive(lineNodes.length - 1);
    var n = STORIES.length;
    var j = (curIdx + 1) % n;
    if (ready[j]) { load(j, true); }               // the machine keeps reading
    else { nowEl.textContent = "eof · the eight are read"; }
  });

  audio.addEventListener("loadedmetadata", function () {
    if (curIdx > -1) ready[curIdx] = true;
    clockEl.textContent = "00:00 / " + fmt(audio.duration);
    paint();
  });

  audio.addEventListener("timeupdate", function () {
    if (curIdx < 0) return;
    var d = audio.duration;
    if (isFinite(d) && d > 0) {
      clockEl.textContent = fmt(audio.currentTime) + " / " + fmt(d);
      if (!seekEl.matches(":active")) {
        seekEl.value = Math.round((audio.currentTime / d) * 1000);
      }
    }
    updateLine();
  });

  audio.addEventListener("error", function () {
    if (curIdx > -1) noSignal(curIdx);
  });

  if (seekEl) {
    seekEl.addEventListener("input", function () {
      if (curIdx < 0) return;
      var d = audio.duration;
      if (isFinite(d) && d > 0) {
        audio.currentTime = (seekEl.value / 1000) * d;
        setActive(lineAt(audio.currentTime));
      }
    });
  }
  if (prevEl) prevEl.addEventListener("click", function () { step(-1); });
  if (nextEl) nextEl.addEventListener("click", function () { step(1); });

  document.addEventListener("keydown", function (e) {
    if (/^(INPUT|TEXTAREA|BUTTON|A)$/.test(e.target.tagName)) return;
    if (e.code === "Space") { e.preventDefault(); toggle(curIdx > -1 ? curIdx : 0); }
    if (e.code === "ArrowRight") { e.preventDefault(); step(1); }
    if (e.code === "ArrowLeft")  { e.preventDefault(); step(-1); }
  });

  /* ----------------------- which audio files exist ---------------------- */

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
