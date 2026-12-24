// Nicola Grillo — personal site interactions
(function () {
  "use strict";

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var isFinePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;

  /* ---------- Animated article covers: still poster only when reduced motion is requested ---------- */
  if (reduceMotion) {
    document.querySelectorAll("video.tech-cover").forEach(function (v) {
      v.removeAttribute("autoplay");
      v.pause();
      v.currentTime = 0;
    });
  }

  /* ---------- Nav scroll state ---------- */
  var nav = document.querySelector(".nav");
  var onScroll = function () {
    if (!nav) return;
    nav.classList.toggle("is-scrolled", window.scrollY > 10);
  };
  document.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- Mobile menu ---------- */
  var toggle = document.querySelector(".nav-toggle");
  var panel = document.querySelector(".mobile-panel");
  var backdrop = document.querySelector(".mobile-backdrop");
  if (toggle && panel) {
    var labelOpen = toggle.dataset.labelOpen || toggle.getAttribute("aria-label");
    var labelClose = toggle.dataset.labelClose || labelOpen;
    var isMenuOpen = function () {
      return panel.classList.contains("is-open");
    };
    var setOpen = function (open) {
      panel.classList.toggle("is-open", open);
      if (backdrop) backdrop.classList.toggle("is-open", open);
      if (nav) nav.classList.toggle("is-menu-open", open);
      toggle.setAttribute("aria-expanded", String(open));
      if (labelOpen) toggle.setAttribute("aria-label", open ? labelClose : labelOpen);
      panel.inert = !open;
      if (open) panel.removeAttribute("inert");
      else panel.setAttribute("inert", "");
    };
    var openMenu = function () {
      setOpen(true);
      var first = panel.querySelector("a");
      if (first) first.focus();
    };
    var closeMenu = function (returnFocus) {
      if (!isMenuOpen()) return;
      setOpen(false);
      if (returnFocus) toggle.focus();
    };
    setOpen(false);
    toggle.addEventListener("click", function () {
      if (isMenuOpen()) closeMenu(false);
      else openMenu();
    });
    if (backdrop) {
      backdrop.addEventListener("click", function () {
        closeMenu(true);
      });
    }
    panel.querySelectorAll("a").forEach(function (a) {
      a.addEventListener("click", function () {
        closeMenu(false);
      });
    });
    document.addEventListener("keydown", function (e) {
      if (isMenuOpen() && e.key === "Escape") closeMenu(true);
    });
    document.addEventListener("focusin", function (e) {
      if (!isMenuOpen()) return;
      var t = e.target;
      if (panel.contains(t) || (nav && nav.contains(t))) return;
      closeMenu(false);
    });
  }

  /* ---------- Active section highlighting ---------- */
  var sections = document.querySelectorAll("main section[id]");
  var navLinks = document.querySelectorAll(".nav-links a[href^='#']");
  if (sections.length && navLinks.length && "IntersectionObserver" in window) {
    var spy = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          var id = entry.target.getAttribute("id");
          navLinks.forEach(function (link) {
            link.classList.toggle("is-active", link.getAttribute("href") === "#" + id);
          });
        });
      },
      { rootMargin: "-45% 0px -50% 0px" }
    );
    sections.forEach(function (s) { spy.observe(s); });
  }

  /* ---------- Reveal on scroll ---------- */
  var revealEls = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && revealEls.length) {
    var ro = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            ro.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -8% 0px" }
    );
    revealEls.forEach(function (el, i) {
      el.style.setProperty("--i", i % 6);
      ro.observe(el);
    });
    // Safety net: some mobile browsers/background tabs throttle or never
    // fire IntersectionObserver callbacks, which would otherwise leave
    // content permanently invisible (opacity:0). Force it visible after
    // a short delay no matter what.
    setTimeout(function () {
      revealEls.forEach(function (el) { el.classList.add("is-visible"); });
      ro.disconnect();
    }, 1500);
  } else {
    revealEls.forEach(function (el) { el.classList.add("is-visible"); });
  }

  /* ---------- Stat count-up ---------- */
  var counters = document.querySelectorAll("[data-count-to]");
  if (counters.length) {
    var animateCount = function (el) {
      var target = parseInt(el.getAttribute("data-count-to"), 10) || 0;
      var suffix = el.getAttribute("data-suffix") || "";
      if (reduceMotion) { el.textContent = target + suffix; return; }
      var start = null;
      var duration = 1100;
      var step = function (ts) {
        if (!start) start = ts;
        var progress = Math.min((ts - start) / duration, 1);
        var eased = 1 - Math.pow(1 - progress, 3);
        el.textContent = Math.round(eased * target) + suffix;
        if (progress < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    };
    if ("IntersectionObserver" in window) {
      var countObs = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              animateCount(entry.target);
              countObs.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.6 }
      );
      counters.forEach(function (c) { countObs.observe(c); });
    } else {
      counters.forEach(animateCount);
    }
  }

  /* ---------- Contact form (direct delivery via FormSubmit, no visible email) ---------- */
  var contactForm = document.querySelector("#contact-form");
  if (contactForm) {
    var statusEl = contactForm.querySelector("[data-form-status]");
    var statusDefault = statusEl ? statusEl.textContent : "";
    var submitBtn = contactForm.querySelector("button[type=submit]");
    contactForm.addEventListener("submit", function (e) {
      e.preventDefault();
      if (submitBtn) submitBtn.disabled = true;
      if (statusEl) statusEl.textContent = contactForm.dataset.sending || statusDefault;
      fetch(contactForm.action, {
        method: "POST",
        headers: { Accept: "application/json" },
        body: new FormData(contactForm)
      })
        .then(function (res) {
          if (!res.ok) throw new Error("bad status " + res.status);
          return res.json();
        })
        .then(function (data) {
          if (data && (data.success === false || data.success === "false")) {
            throw new Error(data.message || "not active");
          }
          if (statusEl) statusEl.textContent = contactForm.dataset.success || statusDefault;
          contactForm.reset();
        })
        .catch(function () {
          if (statusEl) statusEl.textContent = contactForm.dataset.error || statusDefault;
        })
        .finally(function () {
          if (submitBtn) submitBtn.disabled = false;
        });
    });
  }

  /* ---------- Language proficiency bars ---------- */
  var bars = document.querySelectorAll(".lang-bar-fill");
  if (bars.length && "IntersectionObserver" in window) {
    var barObs = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.style.width = entry.target.dataset.fill || "0%";
            barObs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.4 }
    );
    bars.forEach(function (b) { barObs.observe(b); });
  }

  /* ---------- Career timeline (progressive enhancement of [data-career]) ----------
     Without JS the roles are a plain nested list. Here: a proportional year
     axis (2009 -> today), LinkedIn-style durations, a readout, and selectable
     rows (hover = preview, click/tap/focus/Enter = select, arrows move). */
  (function () {
    var root = document.querySelector("[data-career]");
    if (!root) return;
    var list = root.querySelector(".career-list");
    var stepEls = Array.prototype.slice.call(root.querySelectorAll(".career-step"));
    if (!list || !stepEls.length) return;
    var en = (document.documentElement.lang || "").toLowerCase().indexOf("en") === 0;
    var today = new Date();
    var nowM = today.getFullYear() * 12 + today.getMonth();
    function parse(v) {
      if (!v || v === "now") return { m: nowM, exact: true };
      var p = v.split("-");
      var y = parseInt(p[0], 10);
      return p.length > 1 ? { m: y * 12 + parseInt(p[1], 10) - 1, exact: true } : { m: y * 12, exact: false };
    }
    function unit(n, one, many) { return n + " " + (n === 1 ? one : many); }
    function duration(a, b) {
      var n = b - a + 1, y = Math.floor(n / 12), mo = n % 12, out = [];
      if (y) out.push(en ? unit(y, "yr", "yrs") : unit(y, "anno", "anni"));
      if (mo) out.push(en ? unit(mo, "mo", "mos") : unit(mo, "mese", "mesi"));
      return out.join(" ");
    }
    function text(el) { return el ? el.textContent.replace(/\s+/g, " ").trim() : ""; }

    var items = stepEls.map(function (el) {
      var from = parse(el.getAttribute("data-from"));
      var to = parse(el.getAttribute("data-to"));
      var co = el.closest(".career-co");
      var it = {
        el: el, from: from.m, to: to.m, end: to.exact ? to.m + 1 : to.m,
        role: text(el.querySelector(".career-role")),
        company: text(co && co.querySelector(".career-co-name")),
        period: text(el.querySelector(".career-period")),
        curCo: !!(co && co.classList.contains("career-co--current")),
        dur: from.exact && to.exact ? duration(from.m, to.m) : ""
      };
      var meta = el.querySelector(".career-step-meta");
      if (it.dur && meta) {
        var d = document.createElement("span");
        d.className = "career-dur";
        d.textContent = " · " + it.dur;
        meta.appendChild(d);
      }
      var h = el.querySelector(".career-role");
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "career-pick";
      btn.setAttribute("aria-pressed", "false");
      while (h.firstChild) btn.appendChild(h.firstChild);
      h.appendChild(btn);
      it.btn = btn;
      return it;
    });

    var startM = Math.floor(Math.min.apply(null, items.map(function (i) { return i.from; })) / 12) * 12;
    var endM = nowM + 1;
    function pct(m) { return Math.max(0, Math.min(100, (m - startM) / (endM - startM) * 100)); }

    var axis = document.createElement("div");
    axis.className = "career-axis";
    axis.setAttribute("aria-hidden", "true");
    var track = document.createElement("div");
    track.className = "career-track";
    items.forEach(function (it, i) {
      var seg = document.createElement("span");
      seg.className = "career-seg" + (it.curCo ? " is-co-current" : "");
      seg.style.left = pct(it.from) + "%";
      seg.style.width = (pct(it.end) - pct(it.from)) + "%";
      seg.addEventListener("mouseenter", function () { show(i); });
      seg.addEventListener("click", function () { select(i); });
      track.appendChild(seg);
      it.seg = seg;
    });
    var dot = document.createElement("span");
    dot.className = "career-now";
    dot.style.left = pct(nowM + 1) + "%";
    track.appendChild(dot);
    var years = document.createElement("div");
    years.className = "career-years";
    for (var y = startM / 12 + 1; y <= today.getFullYear(); y++) {
      var lab = document.createElement("span");
      lab.className = "career-year" + (y % 4 === 2 ? "" : y % 2 === 0 ? " is-mid" : " is-mid is-minor");
      lab.style.left = pct(y * 12) + "%";
      lab.textContent = String(y);
      years.appendChild(lab);
    }
    axis.appendChild(track);
    axis.appendChild(years);
    var readout = document.createElement("p");
    readout.className = "career-readout";
    readout.setAttribute("aria-hidden", "true");
    root.insertBefore(axis, list);
    root.insertBefore(readout, list);

    var selected = 0;
    items.forEach(function (it, i) { if (it.el.classList.contains("is-current")) selected = i; });
    function show(i) {
      items.forEach(function (it, j) {
        it.el.classList.toggle("is-active", i === j);
        it.seg.classList.toggle("is-active", i === j);
      });
      var it = items[i];
      readout.textContent = "";
      var strong = document.createElement("strong");
      strong.textContent = it.role;
      readout.appendChild(strong);
      readout.appendChild(document.createTextNode(" — " + [it.company, it.period, it.dur].filter(Boolean).join(" · ")));
    }
    function select(i) {
      selected = i;
      items.forEach(function (it, j) { it.btn.setAttribute("aria-pressed", String(i === j)); });
      show(i);
    }
    items.forEach(function (it, i) {
      it.el.addEventListener("mouseenter", function () { show(i); });
      it.btn.addEventListener("click", function () { select(i); });
      it.btn.addEventListener("focus", function () { select(i); });
      it.btn.addEventListener("keydown", function (e) {
        var k = e.key, n = items.length, t = -1;
        if (k === "ArrowDown" || k === "ArrowRight") t = (i + 1) % n;
        else if (k === "ArrowUp" || k === "ArrowLeft") t = (i - 1 + n) % n;
        else if (k === "Home") t = 0;
        else if (k === "End") t = n - 1;
        if (t < 0) return;
        e.preventDefault();
        select(t);
        items[t].btn.focus();
      });
    });
    root.addEventListener("mouseleave", function () { show(selected); });
    root.classList.add("is-enhanced");
    select(selected);
  })();

  /* ---------- Social share ---------- */
  var shareRow = document.querySelector("[data-share]");
  if (shareRow) {
    var pageUrl = window.location.href;
    var pageTitle = document.title;
    var xBtn = shareRow.querySelector("[data-share-x]");
    var liBtn = shareRow.querySelector("[data-share-linkedin]");
    var waBtn = shareRow.querySelector("[data-share-whatsapp]");
    var copyBtn = shareRow.querySelector("[data-share-copy]");
    if (xBtn) xBtn.href = "https://twitter.com/intent/tweet?text=" + encodeURIComponent(pageTitle) + "&url=" + encodeURIComponent(pageUrl);
    if (liBtn) liBtn.href = "https://www.linkedin.com/sharing/share-offsite/?url=" + encodeURIComponent(pageUrl);
    if (waBtn) waBtn.href = "https://wa.me/?text=" + encodeURIComponent(pageTitle + " " + pageUrl);
    if (copyBtn) {
      copyBtn.addEventListener("click", function () {
        var done = function () {
          var original = copyBtn.innerHTML;
          copyBtn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M5 12.5 10 17 19 7" stroke-linecap="round" stroke-linejoin="round"/></svg>';
          setTimeout(function () { copyBtn.innerHTML = original; }, 1800);
        };
        if (navigator.clipboard) {
          navigator.clipboard.writeText(pageUrl).then(done).catch(function () {});
        }
      });
    }
  }

  /* ---------- Footer year ---------- */
  var yearEl = document.querySelector("[data-year]");
  if (yearEl) yearEl.textContent = new Date().getFullYear();

  /* ---------- Back to top ---------- */
  var toTop = document.querySelector(".to-top");
  if (toTop) {
    toTop.addEventListener("click", function (e) {
      e.preventDefault();
      window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" });
    });
  }

  /* ---------- Article audio (pre-rendered neural narration) ---------- */
  var audioEngine = (function () {
    var el = new Audio();
    el.preload = "none";
    var activeKey = null;
    var listeners = [];
    function notify() {
      listeners.forEach(function (l) { l.onState(l.key === activeKey ? state() : "idle"); });
    }
    function state() {
      if (el.error) return "error";
      if (el.paused) return activeKey ? "paused" : "idle";
      return "playing";
    }
    ["play", "pause", "error", "waiting", "playing"].forEach(function (ev) { el.addEventListener(ev, notify); });
    el.addEventListener("ended", function () { activeKey = null; notify(); });

    function toggle(key, src) {
      if (activeKey === key) { if (el.paused) el.play(); else el.pause(); return; }
      el.pause();
      activeKey = key;
      el.src = src;
      el.currentTime = 0;
      el.play().catch(function () { if (!el.error) activeKey = null; notify(); });
    }
    function stop() { el.pause(); el.currentTime = 0; activeKey = null; notify(); }
    function subscribe(key, onState) {
      listeners.push({ key: key, onState: onState });
      onState(key === activeKey ? state() : "idle");
    }
    return { el: el, toggle: toggle, stop: stop, subscribe: subscribe, getActive: function () { return activeKey; } };
  })();

  /* ---------- Blog search + recent-articles carousel ---------- */
  var blogGrid = document.querySelector(".blog-grid");
  if (blogGrid) {
    var allCards = Array.prototype.slice.call(blogGrid.querySelectorAll(".blog-card"));

    var carouselHost = document.querySelector("[data-blog-carousel]");
    if (carouselHost && allCards.length) {
      var slideCount = Math.min(6, allCards.length);
      var track = document.createElement("div");
      track.className = "blog-carousel-track";
      track.setAttribute("role", "list");
      for (var i = 0; i < slideCount; i++) {
        var src = allCards[i];
        var link = src.querySelector(".blog-card-body h2 a");
        var cat = src.querySelector(".blog-category");
        var meta = src.querySelector(".blog-meta");
        if (!link) continue;
        var slide = document.createElement("div");
        slide.className = "blog-carousel-slide";
        slide.setAttribute("role", "listitem");
        slide.innerHTML =
          (cat ? '<span class="blog-category">' + cat.textContent + '</span>' : "") +
          '<h2><a href="' + link.getAttribute("href") + '">' + link.textContent + '</a></h2>' +
          '<div class="blog-meta">' + (meta ? meta.innerHTML : "") + '</div>';
        track.appendChild(slide);
      }
      var wrap = carouselHost.querySelector(".blog-carousel-track-wrap");
      if (wrap) wrap.appendChild(track);
      var navPrev = carouselHost.querySelector("[data-carousel-prev]");
      var navNext = carouselHost.querySelector("[data-carousel-next]");
      function updateNav() {
        if (navPrev) navPrev.disabled = track.scrollLeft <= 4;
        if (navNext) navNext.disabled = track.scrollLeft >= track.scrollWidth - track.clientWidth - 4;
      }
      if (navPrev) navPrev.addEventListener("click", function () { track.scrollBy({ left: -260, behavior: reduceMotion ? "auto" : "smooth" }); });
      if (navNext) navNext.addEventListener("click", function () { track.scrollBy({ left: 260, behavior: reduceMotion ? "auto" : "smooth" }); });
      track.addEventListener("scroll", updateNav, { passive: true });
      updateNav();
    }

    var searchInput = document.querySelector("#blogSearchInput");
    var searchStatus = document.querySelector("[data-blog-search-status]");
    if (searchInput) {
      var normalize = function (s) { return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); };
      var cardIndex = allCards.map(function (card) { return { el: card, text: normalize(card.textContent) }; });
      searchInput.addEventListener("input", function () {
        var q = normalize(searchInput.value.trim());
        var shown = 0;
        cardIndex.forEach(function (entry) {
          var match = !q || entry.text.indexOf(q) !== -1;
          entry.el.hidden = !match;
          if (match) shown++;
        });
        if (searchStatus) {
          searchStatus.textContent = !q ? "" : shown === 0
            ? "Nessun articolo trovato per “" + searchInput.value.trim() + "”."
            : shown + (shown === 1 ? " articolo trovato." : " articoli trovati.");
        }
      });
    }
  }

  var audioIcon = {
    play: '<svg viewBox="0 0 16 16" fill="currentColor"><path d="M4 2.8c0-.9 1-1.4 1.7-.9l8 5.2c.6.4.6 1.3 0 1.7l-8 5.2c-.7.5-1.7 0-1.7-.9V2.8Z"/></svg>',
    pause: '<svg viewBox="0 0 16 16" fill="currentColor"><path d="M4 2.5h2.6v11H4v-11Zm5.4 0H12v11H9.4v-11Z"/></svg>',
    headphones: '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M2.5 9.5v-2a5.5 5.5 0 0 1 11 0v2" stroke-linecap="round"/><rect x="1.8" y="9" width="2.8" height="4.2" rx="1.2"/><rect x="11.4" y="9" width="2.8" height="4.2" rx="1.2"/></svg>',
    spinner: '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="8" cy="8" r="6" stroke-opacity=".25"/><path d="M14 8a6 6 0 0 0-6-6" stroke-linecap="round"/></svg>'
  };

  function formatAudioTime(s) {
    if (!isFinite(s) || s < 0) s = 0;
    var m = Math.floor(s / 60);
    var sec = Math.floor(s % 60);
    return m + ":" + (sec < 10 ? "0" : "") + sec;
  }

  /* ---------- Full article player ---------- */
  var metaEl = document.querySelector(".article-header .article-meta");
  var articleEl = document.querySelector("main article");
  if (metaEl && articleEl) {
    var canonicalLink = document.querySelector('link[rel="canonical"]');
    var slug = canonicalLink
      ? canonicalLink.href.replace(/\/$/, "").split("/").pop()
      : location.pathname.replace(/\/$/, "").split("/").pop();
    var audioSrc = "../../assets/audio/" + slug + ".mp3";
    var rates = [1, 1.25, 1.5, 0.85];
    var rateIndex = 0;

    var player = document.createElement("div");
    // Not ".reveal": the scroll-reveal IntersectionObserver above only
    // scans the DOM once at load time, so an element inserted afterward
    // by this script would keep the ".reveal" base opacity:0 forever.
    player.className = "audio-player";
    player.innerHTML =
      '<div class="audio-player-main">' +
        '<button type="button" class="audio-player-toggle" aria-pressed="false" aria-label="Ascolta l’articolo">' + audioIcon.play + '</button>' +
        '<div class="audio-player-track">' +
          '<input type="range" class="audio-player-seek" min="0" max="1000" value="0" aria-label="Posizione nell’audio">' +
          '<div class="audio-player-time">0:00 / 0:00</div>' +
        '</div>' +
        '<button type="button" class="audio-player-rate" aria-label="Velocità di lettura: 1×">1×</button>' +
      '</div>' +
      '<p class="audio-player-status" aria-live="polite">Ascolta questo articolo</p>';
    metaEl.insertAdjacentElement("afterend", player);

    var toggleBtn = player.querySelector(".audio-player-toggle");
    var seekEl = player.querySelector(".audio-player-seek");
    var timeEl = player.querySelector(".audio-player-time");
    var statusEl = player.querySelector(".audio-player-status");
    var rateBtn = player.querySelector(".audio-player-rate");

    audioEngine.subscribe(slug, function (state) {
      if (state === "playing") {
        toggleBtn.innerHTML = audioIcon.pause;
        toggleBtn.setAttribute("aria-pressed", "true");
        toggleBtn.setAttribute("aria-label", "Metti in pausa la lettura");
        statusEl.textContent = "In ascolto…";
        audioEngine.el.playbackRate = rates[rateIndex];
      } else if (state === "paused") {
        toggleBtn.innerHTML = audioIcon.play;
        toggleBtn.setAttribute("aria-pressed", "false");
        toggleBtn.setAttribute("aria-label", "Riprendi la lettura");
        statusEl.textContent = "Lettura in pausa";
      } else if (state === "error") {
        toggleBtn.innerHTML = audioIcon.play;
        toggleBtn.setAttribute("aria-pressed", "false");
        toggleBtn.setAttribute("aria-label", "Ascolta l’articolo");
        statusEl.textContent = "Audio non disponibile";
      } else {
        toggleBtn.innerHTML = audioIcon.play;
        toggleBtn.setAttribute("aria-pressed", "false");
        toggleBtn.setAttribute("aria-label", "Ascolta l’articolo");
        statusEl.textContent = "Ascolta questo articolo";
      }
    });

    toggleBtn.addEventListener("click", function () {
      audioEngine.toggle(slug, audioSrc);
    });

    audioEngine.el.addEventListener("timeupdate", function () {
      if (audioEngine.getActive() !== slug) return;
      var dur = audioEngine.el.duration;
      var cur = audioEngine.el.currentTime;
      if (isFinite(dur) && dur > 0) seekEl.value = String(Math.round((cur / dur) * 1000));
      var timeText = formatAudioTime(cur) + " / " + formatAudioTime(dur);
      timeEl.textContent = timeText;
      seekEl.setAttribute("aria-valuetext", timeText);
    });
    seekEl.addEventListener("input", function () {
      if (audioEngine.getActive() !== slug) return;
      var dur = audioEngine.el.duration;
      if (isFinite(dur) && dur > 0) audioEngine.el.currentTime = (seekEl.value / 1000) * dur;
    });
    rateBtn.addEventListener("click", function () {
      rateIndex = (rateIndex + 1) % rates.length;
      rateBtn.textContent = rates[rateIndex] + "×";
      rateBtn.setAttribute("aria-label", "Velocità di lettura: " + rates[rateIndex] + "×");
      if (audioEngine.getActive() === slug) audioEngine.el.playbackRate = rates[rateIndex];
    });
  }

  /* ---------- Quick-listen buttons (cards, carousel slides) ---------- */
  function wireListenButton(btn, href) {
    var cardSlug = href.replace(/\/$/, "").split("/").pop();
    var cardSrc = "../assets/audio/" + cardSlug + ".mp3";
    var title = btn.getAttribute("data-listen-title") || "";
    btn.setAttribute("aria-pressed", "false");
    btn.setAttribute("aria-label", "Ascolta: " + title);
    btn.innerHTML = audioIcon.headphones;

    audioEngine.subscribe(cardSlug, function (state) {
      btn.classList.remove("is-loading");
      if (state === "playing") {
        btn.innerHTML = audioIcon.pause;
        btn.setAttribute("aria-pressed", "true");
        btn.setAttribute("aria-label", "Interrompi l’ascolto di: " + title);
      } else if (state === "error") {
        btn.innerHTML = audioIcon.headphones;
        btn.setAttribute("aria-pressed", "false");
        btn.setAttribute("aria-label", "Ascolta: " + title);
      } else {
        btn.innerHTML = audioIcon.headphones;
        btn.setAttribute("aria-pressed", "false");
        btn.setAttribute("aria-label", "Ascolta: " + title);
      }
    });

    btn.addEventListener("click", function () {
      if (audioEngine.getActive() !== cardSlug) {
        btn.classList.add("is-loading");
        btn.innerHTML = audioIcon.spinner;
      }
      audioEngine.toggle(cardSlug, cardSrc);
    });
  }

  // [data-teaser]: cards on the homepages, plain links without a player
  document.querySelectorAll(".blog-card:not([data-teaser]), .blog-carousel-slide").forEach(function (card) {
    var titleLink = card.querySelector("h2 a, h3 a");
    var metaRow = card.querySelector(".blog-meta");
    if (!titleLink || !metaRow) return;
    var listenBtn = document.createElement("button");
    listenBtn.type = "button";
    listenBtn.className = "listen-btn is-icon-only";
    listenBtn.setAttribute("data-listen-title", titleLink.textContent.trim());
    metaRow.appendChild(listenBtn);
    wireListenButton(listenBtn, titleLink.getAttribute("href"));
  });

  if (reduceMotion || !isFinePointer) return; // skip decorative-only motion below

  /* ---------- Custom cursor ---------- */
  var dot = document.querySelector(".cursor-dot");
  var ring = document.querySelector(".cursor-ring");
  if (dot && ring) {
    var mx = -100, my = -100, rx = -100, ry = -100;
    document.addEventListener("mousemove", function (e) {
      mx = e.clientX; my = e.clientY;
      dot.style.transform = "translate(" + mx + "px," + my + "px) translate(-50%,-50%)";
    });
    (function raf() {
      rx += (mx - rx) * 0.16;
      ry += (my - ry) * 0.16;
      ring.style.transform = "translate(" + rx + "px," + ry + "px) translate(-50%,-50%)";
      requestAnimationFrame(raf);
    })();
    document.querySelectorAll("a, button, .career-seg").forEach(function (el) {
      el.addEventListener("mouseenter", function () { ring.classList.add("is-active"); });
      el.addEventListener("mouseleave", function () { ring.classList.remove("is-active"); });
    });
  }

  /* ---------- Magnetic buttons ---------- */
  document.querySelectorAll(".magnetic").forEach(function (el) {
    el.addEventListener("mousemove", function (e) {
      var r = el.getBoundingClientRect();
      var x = e.clientX - r.left - r.width / 2;
      var y = e.clientY - r.top - r.height / 2;
      el.style.transform = "translate(" + x * 0.22 + "px," + y * 0.3 + "px)";
    });
    el.addEventListener("mouseleave", function () {
      el.style.transform = "translate(0,0)";
    });
  });

  /* ---------- Hero blob parallax ---------- */
  var ambience = document.querySelector(".ambience");
  if (ambience) {
    document.addEventListener("mousemove", function (e) {
      var x = (e.clientX / window.innerWidth - 0.5) * 2;
      var y = (e.clientY / window.innerHeight - 0.5) * 2;
      ambience.style.transform = "translate(" + x * 12 + "px," + y * 12 + "px)";
    });
  }
})();
