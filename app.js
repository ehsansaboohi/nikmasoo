/* NIK MASOO — official site logic.
   One audio element. The machine reads; the reading position shows as a thin
   progress bar — no per-line highlight, no scroll chasing. FA/EN switch,
   Bandcamp embeds, existence probe. */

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

  var ui = [];
  var active = -1;      // which story is loaded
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

  /* ---------- language : FA / EN ---------- */

  var langBtn = document.getElementById("lang-btn");
  function applyLang() {
    var fa = false;
    try { fa = localStorage.getItem("nm-lang") === "fa"; } catch (e) {}
    document.body.classList.toggle("fa", fa);
    document.documentElement.lang = fa ? "fa" : "en";
    document.documentElement.dir  = fa ? "rtl" : "ltr";
  }
  if (langBtn) {
    langBtn.addEventListener("click", function () {
      var fa = !document.body.classList.contains("fa");
      try { localStorage.setItem("nm-lang", fa ? "fa" : "en"); } catch (e) {}
      applyLang();
    });
  }
  applyLang();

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
    var play  = el("button", "play", "▶");
    play.type = "button";
    under.appendChild(play);

    var read = el("a", "read", "txt");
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
    screenEl.appendChild(el("div", "ln idle", "nikmasoo@machine:~$ waiting for input _"));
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
      u.play.textContent = playing ? "❚❚" : "▶";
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
    audio.src = "audio/story-" + st.id + ".mp3";
    nowEl.textContent = "STORY " + st.id + " · " + st.name;
    nowEl.classList.remove("dead");
    statusEl.textContent = "reading";
    clockEl.textContent = "00:00 / 00:00";
    posEl.textContent = "— / " + st.lines.length;
    if (play) audio.play().catch(function () { noSignal(i); });
    paint();
  }

  function noSignal(i) {
    if (i > -1) { ready[i] = false; }
    nowEl.textContent = "no signal · audio not published";
    nowEl.classList.add("dead");
    statusEl.textContent = "no signal";
    clockEl.textContent = "00:00 / 00:00";
    progEl.style.width = "0";
    paint();
  }

  audio.addEventListener("play",  paint);
  audio.addEventListener("pause", paint);
  audio.addEventListener("ended", function () { paint(); statusEl.textContent = "done"; });

  audio.addEventListener("loadedmetadata", function () {
    if (active > -1) ready[active] = true;
    clockEl.textContent = "00:00 / " + fmt(audio.duration);
    paint();
  });

  audio.addEventListener("timeupdate", function () {
    if (active < 0) return;
    var d = audio.duration;
    if (!isFinite(d) || d <= 0) return;
    clockEl.textContent = fmt(audio.currentTime) + " / " + fmt(d);
    /* reading position: thin green bar only — no line highlight, no scrolling */
    progEl.style.width = ((audio.currentTime / d) * 100).toFixed(2) + "%";
    var n = STORIES[active].lines.length;
    var k = Math.min(n, Math.floor((audio.currentTime / d) * n) + 1);
    posEl.textContent = k + " / " + n;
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
      fetch("audio/story-" + st.id + ".mp3", { method: "HEAD" })
        .then(function (r) { ready[i] = r.ok; })
        .catch(function () { ready[i] = false; })
        .then(paint);
    });
  }

  /* ---------- bandcamp embeds : fill album ids, embeds appear ---------- */

  document.querySelectorAll(".bc-slot").forEach(function (slot) {
    var id = (slot.getAttribute("data-bc-album") || "").trim();
    if (!/^\d+$/.test(id)) {
      slot.appendChild(el("p", "bc-empty",
        "bandcamp player · put the album id in data-bc-album (share/embed → iframe → album=…)"));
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
  if (yr) yr.textContent = String(new Date().getFullYear());

  idleScreen();
  paint();
  probe();
})();
