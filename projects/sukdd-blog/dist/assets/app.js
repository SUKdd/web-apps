(function () {
  "use strict";

  var root = document.documentElement;
  var reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  function motionEnabled() {
    return !reducedMotion.matches && root.getAttribute("data-motion") !== "off";
  }

  function ready(fn) {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", fn);
    else fn();
  }

  function setupTheme() {
    var button = document.querySelector(".theme-toggle");
    if (!button) return;

    function current() {
      return root.getAttribute("data-theme") === "dark" ? "dark" : "light";
    }

    function sync() {
      var dark = current() === "dark";
      button.setAttribute("aria-label", dark ? "切换到浅色模式" : "切换到深色模式");
      button.setAttribute("title", dark ? "切换到浅色模式" : "切换到深色模式");
    }

    var switching = false;
    button.addEventListener("click", function () {
      if (switching) return;
      var next = current() === "dark" ? "light" : "dark";
      function apply() {
        root.setAttribute("data-theme", next);
        try { localStorage.setItem("sukdd-theme", next); } catch (e) {}
        sync();
      }
      if (!document.startViewTransition || !motionEnabled()) {
        apply();
        return;
      }
      var rect = button.getBoundingClientRect();
      root.style.setProperty("--theme-x", (rect.left + rect.width / 2) + "px");
      root.style.setProperty("--theme-y", (rect.top + rect.height / 2) + "px");
      root.setAttribute("data-theme-transition", "");
      switching = true;
      var transition = document.startViewTransition(apply);
      function finish() {
        root.removeAttribute("data-theme-transition");
        switching = false;
      }
      transition.finished.then(finish, finish);
    });

    sync();
  }

  function setupHeader() {
    var head = document.querySelector(".site-head");
    if (!head) return;
    function onScroll() {
      head.classList.toggle("is-scrolled", window.scrollY > 8);
    }
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  function setupReveal() {
    var items = document.querySelectorAll(".reveal");
    if (!items.length) return;

    if (!("IntersectionObserver" in window)) {
      items.forEach(function (el) { el.classList.add("is-in"); });
      return;
    }

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-in");
        observer.unobserve(entry.target);
      });
    }, { threshold: 0.1, rootMargin: "0px 0px -40px 0px" });

    items.forEach(function (el) { observer.observe(el); });
  }

  function setupProgress() {
    var bar = document.querySelector(".read-progress");
    if (!bar) return;
    var ticking = false;

    function update() {
      var doc = document.documentElement;
      var max = doc.scrollHeight - window.innerHeight;
      var ratio = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
      bar.style.width = (ratio * 100).toFixed(2) + "%";
      ticking = false;
    }

    function request() {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(update);
    }

    update();
    window.addEventListener("scroll", request, { passive: true });
    window.addEventListener("resize", request);
  }

  function setupToc() {
    var body = document.querySelector(".post-body");
    var targets = document.querySelectorAll("[data-toc]");
    if (!body || !targets.length) return;

    var headings = Array.prototype.slice.call(body.querySelectorAll("h2[id]"));
    if (!headings.length) return;

    var links = [];

    targets.forEach(function (target) {
      var isList = target.tagName === "OL" || target.tagName === "UL";
      headings.forEach(function (heading) {
        var clone = heading.cloneNode(true);
        clone.querySelectorAll(".n").forEach(function (n) { n.remove(); });
        var text = clone.textContent.replace(/\s+/g, " ").trim();
        var link = document.createElement("a");
        link.href = "#" + heading.id;
        link.textContent = text;
        if (isList) {
          var li = document.createElement("li");
          li.appendChild(link);
          target.appendChild(li);
        } else {
          target.appendChild(link);
        }
        if (!isList) links.push(link);
      });
    });

    if (!links.length) return;

    function setActive(id) {
      links.forEach(function (link) {
        link.classList.toggle("is-active", link.getAttribute("href") === "#" + id);
      });
    }

    var ticking = false;
    function onScroll() {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(function () {
        var current = headings[0].id;
        var threshold = 150;
        headings.forEach(function (heading) {
          if (heading.getBoundingClientRect().top <= threshold) current = heading.id;
        });
        setActive(current);
        ticking = false;
      });
    }

    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      try {
        document.execCommand("copy") ? resolve() : reject();
      } catch (e) {
        reject(e);
      } finally {
        document.body.removeChild(area);
      }
    });
  }

  function setupCopy() {
    var buttons = document.querySelectorAll(".code .copy");
    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        var block = button.closest(".code");
        var code = block && block.querySelector("pre code");
        if (!code) return;
        var original = button.textContent;
        copyText(code.innerText).then(function () {
          button.textContent = "已复制";
          window.setTimeout(function () { button.textContent = original; }, 1600);
        }).catch(function () {
          button.textContent = "复制失败";
          window.setTimeout(function () { button.textContent = original; }, 1600);
        });
      });
    });
  }

  function setupArchive() {
    var list = document.getElementById("archiveList");
    if (!list) return;

    var rows = Array.prototype.slice.call(list.querySelectorAll(".archive-row"));
    var search = document.getElementById("archiveSearch");
    var count = document.getElementById("archiveCount");
    var empty = document.getElementById("archiveEmpty");
    var reset = document.getElementById("archiveReset");
    var chips = Array.prototype.slice.call(document.querySelectorAll(".filter-chip"));
    var state = { q: "", cat: "all" };
    var filters = document.querySelector(".archive-filters");
    var pill = document.createElement("span");
    pill.className = "filter-pill";
    pill.setAttribute("aria-hidden", "true");
    if (filters) filters.prepend(pill);

    function positionPill() {
      var active = filters && filters.querySelector(".is-active");
      if (!active) return;
      pill.style.width = active.offsetWidth + "px";
      pill.style.height = active.offsetHeight + "px";
      pill.style.transform = "translate(" + active.offsetLeft + "px," + active.offsetTop + "px)";
    }
    if (filters && "ResizeObserver" in window) new ResizeObserver(positionPill).observe(filters);
    window.addEventListener("resize", positionPill);

    function normalize(value) {
      return String(value || "").toLowerCase().replace(/\s+/g, " ").trim();
    }

    rows.forEach(function (row) {
      row.haystack = normalize(row.getAttribute("data-search") + " " + row.textContent);
    });

    function apply(animate) {
      var query = normalize(state.q);
      var shown = 0;

      rows.forEach(function (row) {
        var byCat = state.cat === "all" || row.getAttribute("data-cat") === state.cat;
        var byQuery = !query || row.haystack.indexOf(query) !== -1;
        var visible = byCat && byQuery;
        row.hidden = !visible;
        row.classList.remove("is-entering");
        if (visible) {
          row.style.setProperty("--row-delay", Math.min(shown * 35, 140) + "ms");
          if (animate && motionEnabled()) {
            void row.offsetWidth;
            row.classList.add("is-entering");
          }
          shown++;
        }
      });

      if (count) {
        count.textContent = (query || state.cat !== "all")
          ? "找到 " + shown + " 篇文章"
          : "共 " + shown + " 篇文章";
      }
      if (empty) empty.hidden = shown !== 0;
      list.hidden = shown === 0;
    }

    function setChip(active) {
      chips.forEach(function (chip) {
        var on = chip === active;
        chip.classList.toggle("is-active", on);
        chip.setAttribute("aria-pressed", on ? "true" : "false");
      });
      positionPill();
    }

    positionPill();
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        state.cat = chip.getAttribute("data-filter");
        setChip(chip);
        apply(true);
      });
    });

    if (search) {
      search.addEventListener("input", function () {
        state.q = search.value;
        apply();
      });
    }

    function clear() {
      state.q = "";
      state.cat = "all";
      if (search) search.value = "";
      setChip(chips.filter(function (chip) {
        return chip.getAttribute("data-filter") === "all";
      })[0] || null);
      apply();
      if (search) search.focus();
    }

    if (reset) reset.addEventListener("click", clear);

    document.addEventListener("keydown", function (event) {
      var tag = document.activeElement ? document.activeElement.tagName : "";
      var typing = /^(INPUT|TEXTAREA|SELECT)$/.test(tag);
      if (event.key === "/" && !typing && !event.ctrlKey && !event.metaKey && !event.altKey) {
        event.preventDefault();
        if (search) search.focus();
      }
      if (event.key === "Escape" && search && document.activeElement === search) {
        if (search.value) {
          search.value = "";
          state.q = "";
          apply();
        } else {
          search.blur();
        }
      }
    });

    apply();
  }

  function setupYear() {
    document.querySelectorAll("[data-year]").forEach(function (el) {
      el.textContent = String(new Date().getFullYear());
    });
  }

  function setupMotion() {
    var preference = "on";
    try { preference = localStorage.getItem("sukdd-motion") || "on"; } catch (e) {}
    var dock = document.createElement("div");
    dock.className = "page-dock";
    dock.innerHTML = '<button type="button" class="dock-button back-top" aria-label="回到顶部"><svg class="progress-ring" viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="20"/></svg><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M6 11l6-6 6 6"/></svg><span class="dock-tip">回到顶部</span></button><button type="button" class="dock-button motion-toggle" aria-label="动态效果" aria-pressed="true"><svg class="motion-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6v12M15 6v12"/></svg><svg class="motion-play" viewBox="0 0 24 24" aria-hidden="true"><path d="m9 5 10 7-10 7Z"/></svg><span class="dock-tip"></span></button>';
    document.body.appendChild(dock);
    var toggle = dock.querySelector(".motion-toggle");
    var top = dock.querySelector(".back-top");
    var tip = toggle.querySelector(".dock-tip");

    function sync() {
      var on = preference !== "off" && !reducedMotion.matches;
      root.setAttribute("data-motion", on ? "on" : "off");
      toggle.setAttribute("aria-pressed", String(on));
      toggle.disabled = reducedMotion.matches;
      tip.textContent = reducedMotion.matches ? "已遵循系统减弱动态效果" : on ? "暂停动态效果" : "开启动效";
      toggle.title = tip.textContent;
    }
    sync();
    reducedMotion.addEventListener("change", sync);
    toggle.addEventListener("click", function () {
      preference = preference === "off" ? "on" : "off";
      try { localStorage.setItem("sukdd-motion", preference); } catch (e) {}
      sync();
    });
    top.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: motionEnabled() ? "smooth" : "instant" });
      var main = document.getElementById("main");
      if (main) {
        main.setAttribute("tabindex", "-1");
        main.focus({ preventScroll: true });
      }
    });
    var scheduled = false;
    function update() {
      var max = root.scrollHeight - innerHeight;
      dock.style.setProperty("--page-progress", max > 0 ? Math.min(1, Math.max(0, scrollY / max)) : 0);
      top.classList.toggle("is-visible", scrollY > 360);
      scheduled = false;
    }
    function request() {
      if (scheduled) return;
      scheduled = true;
      requestAnimationFrame(update);
    }
    update();
    addEventListener("scroll", request, { passive: true });
    addEventListener("resize", request);
    if ("ResizeObserver" in window) new ResizeObserver(request).observe(document.body);
    function visibility() { root.classList.toggle("is-background", document.hidden); }
    document.addEventListener("visibilitychange", visibility);
    visibility();
  }

  function setupPointerEffects() {
    var finePointer = window.matchMedia("(hover: hover) and (pointer: fine)");
    var hero = document.querySelector(".hero");
    var cards = document.querySelectorAll(".post-card, .featured");
    function attach(element, isHero) {
      var frame = 0;
      element.addEventListener("pointermove", function (event) {
        if (!motionEnabled() || !finePointer.matches) return;
        cancelAnimationFrame(frame);
        frame = requestAnimationFrame(function () {
          var rect = element.getBoundingClientRect();
          var x = event.clientX - rect.left;
          var y = event.clientY - rect.top;
          if (isHero) {
            element.style.setProperty("--pan-x", ((x / rect.width - .5) * -14) + "px");
            element.style.setProperty("--pan-y", ((y / rect.height - .5) * -10) + "px");
            element.style.setProperty("--reticle-x", ((x / rect.width - .5) * 9) + "px");
            element.style.setProperty("--reticle-y", ((y / rect.height - .5) * 7) + "px");
          } else {
            element.style.setProperty("--spot-x", x + "px");
            element.style.setProperty("--spot-y", y + "px");
            element.style.setProperty("--tilt-x", ((.5 - y / rect.height) * 2) + "deg");
            element.style.setProperty("--tilt-y", ((x / rect.width - .5) * 2) + "deg");
          }
        });
      }, { passive: true });
      element.addEventListener("pointerleave", function () {
        cancelAnimationFrame(frame);
        ["--pan-x", "--pan-y", "--reticle-x", "--reticle-y", "--tilt-x", "--tilt-y"].forEach(function (key) { element.style.removeProperty(key); });
      });
    }
    if (hero) attach(hero, true);
    cards.forEach(function (card) { attach(card, false); });
  }

  ready(function () {
    setupMotion();
    setupPointerEffects();
    setupTheme();
    setupHeader();
    setupReveal();
    setupProgress();
    setupToc();
    setupCopy();
    setupArchive();
    setupYear();
  });
})();
