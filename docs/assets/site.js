/* AGENTS.md Standard — progressive enhancement. No dependencies. */
(function () {
  "use strict";

  var root = document.documentElement;
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Theme ---------- */
  var themeBtn = document.querySelector(".js-theme");
  var themeColor = document.querySelector('meta[name="theme-color"]');

  function applyTheme(theme, persist) {
    root.dataset.theme = theme;
    if (persist !== false) {
      try { localStorage.setItem("agents-theme", theme); } catch (e) { /* ignore */ }
    }
    if (themeColor) themeColor.setAttribute("content", theme === "dark" ? "#070b16" : "#ffffff");
    if (themeBtn) {
      themeBtn.setAttribute(
        "aria-label",
        theme === "dark" ? "Switch to light theme" : "Switch to dark theme"
      );
    }
  }

  applyTheme(root.dataset.theme === "dark" ? "dark" : "light", false);
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      applyTheme(root.dataset.theme === "dark" ? "light" : "dark");
    });
  }

  /* ---------- Mobile menu ---------- */
  var menuBtn = document.querySelector(".js-menu");
  var panel = document.getElementById("mobile-panel");

  function closeMenu() {
    if (!panel || !menuBtn) return;
    panel.hidden = true;
    panel.dataset.open = "false";
    menuBtn.setAttribute("aria-expanded", "false");
  }

  if (menuBtn && panel) {
    menuBtn.addEventListener("click", function () {
      var willOpen = panel.hidden;
      panel.hidden = !willOpen;
      panel.dataset.open = willOpen ? "true" : "false";
      menuBtn.setAttribute("aria-expanded", willOpen ? "true" : "false");
    });
    panel.addEventListener("click", function (e) {
      if (e.target.closest("a")) closeMenu();
    });
    window.addEventListener("resize", function () {
      if (window.innerWidth > 980) closeMenu();
    });
  }

  /* ---------- Copy buttons ---------- */
  function copyText(text, btn, label) {
    function done(ok) {
      btn.textContent = ok ? "Copied" : "Failed";
      window.setTimeout(function () { btn.textContent = label; }, 1400);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(false); });
      return;
    }
    var area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
    document.body.removeChild(area);
    done(ok);
  }

  Array.prototype.forEach.call(document.querySelectorAll(".code-block"), function (block) {
    var pre = block.querySelector("pre");
    if (!pre) return;
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "copy-btn";
    btn.textContent = "Copy";
    btn.setAttribute("aria-label", "Copy code");
    btn.addEventListener("click", function () {
      copyText(pre.innerText, btn, "Copy");
    });
    block.appendChild(btn);
  });

  Array.prototype.forEach.call(document.querySelectorAll(".install-box"), function (box) {
    var code = box.querySelector("code");
    if (!code) return;
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "btn btn-small btn-ghost";
    btn.textContent = "Copy";
    btn.addEventListener("click", function () {
      copyText(code.innerText.trim(), btn, "Copy");
    });
    box.appendChild(btn);
  });

  /* ---------- Reveal on scroll ---------- */
  var revealEls = document.querySelectorAll(".reveal");
  if (revealEls.length) {
    if (reduced || !("IntersectionObserver" in window)) {
      Array.prototype.forEach.call(revealEls, function (el) { el.classList.add("is-visible"); });
    } else {
      var revealObserver = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            revealObserver.unobserve(entry.target);
          }
        });
      }, { threshold: 0.12 });
      Array.prototype.forEach.call(revealEls, function (el) { revealObserver.observe(el); });
    }
  }

  /* ---------- Table of contents ---------- */
  var tocLinks = Array.prototype.slice.call(document.querySelectorAll('.toc a[href^="#"]'));
  if (tocLinks.length && "IntersectionObserver" in window) {
    var byHeading = new Map();
    tocLinks.forEach(function (link) {
      var id = decodeURIComponent(link.getAttribute("href").slice(1));
      var heading = document.getElementById(id);
      if (heading) byHeading.set(heading, link);
    });
    if (byHeading.size) {
      var tocObserver = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          tocLinks.forEach(function (link) { link.classList.remove("active"); });
          var link = byHeading.get(entry.target);
          if (link) link.classList.add("active");
        });
      }, { rootMargin: "-80px 0px -70% 0px", threshold: 0 });
      byHeading.forEach(function (_link, heading) { tocObserver.observe(heading); });
    }
  }

  /* ---------- Search ---------- */
  var dialog = document.getElementById("search-dialog");
  var input = document.getElementById("search-input");
  var results = document.getElementById("search-results");
  var searchButtons = document.querySelectorAll(".js-search");
  var indexPromise = null;
  var items = [];
  var selected = -1;

  function loadIndex() {
    if (!indexPromise) {
      indexPromise = fetch(new URL("search-index.json", document.baseURI), { cache: "force-cache" })
        .then(function (response) {
          if (!response.ok) throw new Error("search index");
          return response.json();
        });
    }
    return indexPromise;
  }

  function openSearch() {
    if (!dialog) return;
    if (typeof dialog.showModal === "function") {
      if (!dialog.open) dialog.showModal();
    } else {
      dialog.setAttribute("open", "");
    }
    if (input) {
      input.value = "";
      input.focus();
    }
    renderResults("");
    loadIndex().then(function (data) {
      items = Array.isArray(data) ? data : [];
      renderResults(input ? input.value : "");
    }).catch(function () {
      if (results) {
        results.textContent = "";
        var p = document.createElement("p");
        p.className = "search-empty";
        p.textContent = "Search is unavailable on this page.";
        results.appendChild(p);
      }
    });
  }

  Array.prototype.forEach.call(searchButtons, function (button) {
    button.addEventListener("click", openSearch);
  });

  document.addEventListener("keydown", function (e) {
    var isTyping = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName);
    if ((e.metaKey || e.ctrlKey) && String(e.key).toLowerCase() === "k") {
      e.preventDefault();
      openSearch();
    } else if (e.key === "/" && !isTyping) {
      e.preventDefault();
      openSearch();
    }
  });

  if (dialog) {
    dialog.addEventListener("click", function (e) {
      if (e.target === dialog) dialog.close();
    });
    dialog.addEventListener("close", function () { selected = -1; });
  }

  function score(item, query) {
    var title = String(item.t || "").toLowerCase();
    var desc = String(item.d || "").toLowerCase();
    var section = String(item.s || "").toLowerCase();
    var total = 0;
    if (title === query) total += 100;
    if (title.indexOf(query) === 0) total += 50;
    if (title.indexOf(query) >= 0) total += 20;
    if (desc.indexOf(query) >= 0) total += 6;
    if (section.indexOf(query) >= 0) total += 3;
    return total;
  }

  function renderResults(query) {
    if (!results) return;
    query = query.trim().toLowerCase();
    results.textContent = "";
    if (!query) {
      var hint = document.createElement("p");
      hint.className = "search-empty";
      hint.textContent = "Start typing to search.";
      results.appendChild(hint);
      selected = -1;
      return;
    }
    var list = items
      .map(function (item) { return [score(item, query), item]; })
      .filter(function (pair) { return pair[0] > 0; })
      .sort(function (a, b) { return b[0] - a[0]; })
      .slice(0, 12)
      .map(function (pair) { return pair[1]; });

    if (!list.length) {
      var empty = document.createElement("p");
      empty.className = "search-empty";
      empty.textContent = "No matches for \u201c" + query + "\u201d.";
      results.appendChild(empty);
      selected = -1;
      return;
    }

    list.forEach(function (item) {
      var link = document.createElement("a");
      link.className = "search-result";
      link.href = item.u;
      link.setAttribute("role", "option");

      var section = document.createElement("span");
      section.className = "sr-section";
      section.textContent = item.s || "Docs";

      var title = document.createElement("span");
      title.className = "sr-title";
      title.textContent = item.t;

      var desc = document.createElement("span");
      desc.className = "sr-desc";
      desc.textContent = item.d || "";

      link.appendChild(section);
      link.appendChild(title);
      link.appendChild(desc);
      results.appendChild(link);
    });
    selected = 0;
    highlight();
  }

  function resultLinks() {
    return results ? Array.prototype.slice.call(results.querySelectorAll(".search-result")) : [];
  }

  function highlight() {
    resultLinks().forEach(function (link, i) {
      link.setAttribute("aria-selected", i === selected ? "true" : "false");
    });
    var current = resultLinks()[selected];
    if (current && current.scrollIntoView) current.scrollIntoView({ block: "nearest" });
  }

  if (input) {
    input.addEventListener("input", function () { renderResults(input.value); });
  }

  document.addEventListener("keydown", function (e) {
    if (!dialog || !dialog.open) return;
    var links = resultLinks();
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      if (!links.length) return;
      e.preventDefault();
      selected = (selected + (e.key === "ArrowDown" ? 1 : -1) + links.length) % links.length;
      highlight();
    } else if (e.key === "Enter") {
      if (links[selected]) {
        e.preventDefault();
        window.location.href = links[selected].href;
      }
    }
  });

  /* ---------- Typewriter agent run ---------- */
  var terminal = document.getElementById("agent-run");
  var source = document.getElementById("agent-run-text");
  if (terminal && source) {
    var text = source.textContent.replace(/^\n/, "").replace(/\s+$/, "");
    var target = terminal.querySelector("code") || terminal;
    if (reduced) {
      target.textContent = text;
    } else {
      var caret = document.createElement("span");
      caret.className = "caret";
      caret.setAttribute("aria-hidden", "true");
      terminal.appendChild(caret);
      var pos = 0;
      var tick = function () {
        target.appendChild(document.createTextNode(text.slice(pos, pos + 2)));
        pos += 2;
        if (pos < text.length) {
          window.setTimeout(tick, 12);
        } else if (caret.parentNode) {
          caret.remove();
        }
      };
      target.textContent = "";
      window.setTimeout(tick, 450);
    }
  }
})();
