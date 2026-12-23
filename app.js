/* NIK MASOO — official site logic. Shared by EN (index.html) and FA (fa/index.html).
   One audio element. The machine reads; the reading position shows as a thin
   progress bar — no per-line highlight, no scroll chasing. */

(function () {
  "use strict";

  var STORIES = window.NIKMASOO_STORIES || [];
  var audio    = document.getElementById("player");
  var screenEl = document.getElementById("screen");
  var nowEl    = document.getElementById("now");
  var posEl    = document.getElementById("pos");
  var clockEl  = document.getElementById("clock");
  var statusEl = document.getElementById("term-status");
  var progEl   = document.getElementById("prog-fill");
  var rack     = document.getElementById("rack");

  var FA = document.body.getAttribute("data-lang") === "fa";
  /* from fa/, assets live one level up */
  var BASE = FA ? "../" : "";

  var STR = FA ? {
    idle:     "بی‌کار — یکی از داستان‌ها را انتخاب کن",
    waiting:  "nikmasoo@machine:~$ در انتظار ورود _",
    reading:  "در حال خواندن",
    noSignal: "بدون سیگنال · صدا منتشر نشده",
    noSigTag: "no signal",
    done:     "پایان",
    story:    "داستان",
    play:     "▶",
    pause:    "❚❚",
    read:     "متن",
    bcEmpty:  "پخش‌کنندهٔ بندکمپ · شناسهٔ آلبوم را در data-bc-album بگذارید (share/embed ← iframe ← album=…)"
  } : {
    idle:     "idle — choose a story below",
    waiting:  "nikmasoo@machine:~$ waiting for input _",
    reading:  "reading",
    noSignal: "no signal · audio not published",
    noSigTag: "no signal",
    done:     "done",
    story:    "STORY",
    play:     "▶",
    pause:    "❚❚",
    read:     "txt",
    bcEmpty:  "bandcamp player · put the album id in data-bc-album (share/embed → iframe → album=…)"
  };

  /* persian digits for the fa version */
  function num(x) {
    if (!FA) return String(x);
    var d = "۰۱۲۳۴۵۶۷۸۹";
    return String(x).replace(/[0-9]/g, function (c) { return d[+c]; });
  }

  var ui = [];
  var active = -1;
  var ready = {};

  function el(tag, cls, txt) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (txt != null) e.textContent = txt;
    return e;
  }

  function fmt(s) {
    if (!isFinite(s) || s < 0) s = 0;
    var m = Math.floor(s / 60), x = Math.floor(s % 60);
    return num((m < 10 ? "0" : "") + m + ":" + (x < 10 ? "0" : "") + x);
  }

  /* ---------- the rack ---------- */

  STORIES.forEach(function (st, i) {
    var card = el("div", "card");

    var cover = el("button", "cover");
    cover.type = "button";
    cover.setAttribute("aria-label", STR.story + " " + st.id + " — " + st.name);
    cover.appendChild(el("span", "cov-id", STR.story + " " + num(st.id)));
    cover.appendChild(el("span", "cov-name", st.name));
    cover.appendChild(el("span", "cov-mark", "▶"));
    card.appendChild(cover);

    var under = el("div", "under");
    var play  = el("button", "play", STR.play);
    play.type = "button";
    under.appendChild(play);

    var read = el("a", "read", STR.read);
    read.href = BASE + "story-" + st.id + ".html";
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
    screenEl.appendChild(el("div", "ln idle", STR.waiting));
    active = -1;
  }

  function render(i) {
    var st = STORIES[i];
    screenEl.textContent = "";
    st.lines.forEach(function (l) {
      screenEl.appendChild(el("div", "ln" + (l.c ? " " + l.c : ""), l.t || "\u00a0"));
    });
    screenEl.scrollTop = 0;
  }

  /* ---------- buttons ---------- */

  function paint() {
    ui.forEach(function (u, i) {
      var playing = (i === active) && !audio.paused && !audio.ended;
      u.play.textContent = playing ? STR.pause : STR.play;
      u.play.classList.toggle("on", playing);
      u.cover.classList.toggle("dead", ready[i] === false);
      u.play.classList.toggle("dead", ready[i] === false);
    });
  }

  /* ---------- transport ---------- */

  function toggle(i) {
    if (active === i && !audio.paused) { audio.pause(); return; }
    if (active === i && audio.src) {
      audio.play().catch(function () { noSignal(i); });
      return;
    }
    load(i, true);
  }

  function load(i, play) {
    var st = STORIES[i];
    active = i;
    render(i);
    audio.src = BASE + "audio/story-" + st.id + ".mp3";
    nowEl.textContent = STR.story + " " + num(st.id) + " · " + st.name;
    nowEl.classList.remove("dead");
    statusEl.textContent = STR.reading;
    clockEl.textContent = fmt(0) + " / " + fmt(0);
    posEl.textContent = num("—") + " / " + num(st.lines.length);
    if (play) audio.play().catch(function () { noSignal(i); });
    paint();
  }

  function noSignal(i) {
    if (i > -1) { ready[i] = false; }
    nowEl.textContent = STR.noSignal;
    nowEl.classList.add("dead");
    statusEl.textContent = STR.noSigTag;
    clockEl.textContent = fmt(0) + " / " + fmt(0);
    progEl.style.width = "0";
    paint();
  }

  audio.addEventListener("play",  paint);
  audio.addEventListener("pause", paint);
  audio.addEventListener("ended", function () {
    paint();
    statusEl.textContent = STR.done;
  });

  audio.addEventListener("loadedmetadata", function () {
    if (active > -1) ready[active] = true;
    clockEl.textContent = fmt(0) + " / " + fmt(audio.duration);
    paint();
  });

  audio.addEventListener("timeupdate", function () {
    if (active < 0) return;
    var d = audio.duration;
    if (!isFinite(d) || d <= 0) return;
    clockEl.textContent = fmt(audio.currentTime) + " / " + fmt(d);
    /* reading position: thin green bar only — no highlight, no scrolling */
    progEl.style.width = ((audio.currentTime / d) * 100).toFixed(2) + "%";
    var n = STORIES[active].lines.length;
    var k = Math.min(n, Math.floor((audio.currentTime / d) * n) + 1);
    posEl.textContent = num(k) + " / " + num(n);
  });

  audio.addEventListener("error", function () {
    if (active > -1) noSignal(active);
  });

  document.addEventListener("keydown", function (e) {
    if (e.code !== "Space") return;
    if (/^(INPUT|TEXTAREA|BUTTON|A)$/.test(e.target.tagName)) return;
    e.preventDefault();
    toggle(active > -1 ? active : 0);
  });

  /* ---------- which audio files exist ---------- */

  function probe() {
    if (location.protocol === "file:") return;
    STORIES.forEach(function (st, i) {
      fetch(BASE + "audio/story-" + st.id + ".mp3", { method: "HEAD" })
        .then(function (r) { ready[i] = r.ok; })
        .catch(function () { ready[i] = false; })
        .then(paint);
    });
  }

  /* ---------- bandcamp embeds : fill data-bc-album, player appears ---------- */

  document.querySelectorAll(".bc-slot").forEach(function (slot) {
    var id = (slot.getAttribute("data-bc-album") || "").trim();
    if (!/^\d+$/.test(id)) {
      slot.appendChild(el("p", "bc-empty", STR.bcEmpty));
      return;
    }
    var ifr = document.createElement("iframe");
    ifr.style.width = "100%";
    ifr.style.height = "120px";
    ifr.src = "https://bandcamp.com/EmbeddedPlayer/album=" + id +
              "/size=large/bgcol=1c1b17/linkcol=6fb99a/tracklist=false/artwork=small/transparent=true/";
    ifr.loading = "lazy";
    ifr.allow = "autoplay; clipboard-write; encrypted-media";
    slot.textContent = "";
    slot.appendChild(ifr);
  });

  var yr = document.getElementById("yr");
  if (yr) yr.textContent = FA ? num(new Date().getFullYear()) : String(new Date().getFullYear());

  idleScreen();
  paint();
  probe();
})();
