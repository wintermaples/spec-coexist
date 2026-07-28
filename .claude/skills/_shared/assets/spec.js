// spec-coexist assets v2.0.0
// Shared runtime for spec-coexist HTML spec documents.
// Renders metadata badges, a table of contents, and Mermaid diagrams with
// pan/zoom. Vanilla JS, no build step. The only network dependency is the
// Mermaid CDN import; everything else works offline / from file://.

(function () {
  "use strict";

  var MERMAID_CDN = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";

  document.addEventListener("DOMContentLoaded", function () {
    renderMetaBadges();
    buildToc();
    renderMermaid();
  });

  // --- Metadata badges -----------------------------------------------------

  function renderMetaBadges() {
    var header = document.querySelector("header");
    var metaEl = document.getElementById("spec-meta");
    if (!header || !metaEl) return;

    var meta;
    try {
      meta = JSON.parse(metaEl.textContent);
    } catch (e) {
      var err = document.createElement("div");
      err.className = "spec-meta-error";
      err.textContent = "spec-meta parse error: " + e.message;
      header.insertBefore(err, header.firstChild);
      return;
    }

    var box = document.createElement("div");
    box.className = "meta-badges";
    [
      meta.id,
      meta.version ? "v" + meta.version : null,
      meta.status || null
    ].forEach(function (label, i) {
      if (!label) return;
      var b = document.createElement("span");
      b.className = "badge" + (i === 2 ? " badge-status-" + meta.status : "");
      b.textContent = label;
      box.appendChild(b);
    });

    var h1 = header.querySelector("h1");
    if (h1 && h1.nextSibling) header.insertBefore(box, h1.nextSibling);
    else header.appendChild(box);
  }

  // --- Table of contents ---------------------------------------------------

  function buildToc() {
    var toc = document.getElementById("toc");
    if (!toc) return;

    var scope = document.querySelector("main") || document.body;
    var headings = scope.querySelectorAll("h2[id], h3[id]");
    if (!headings.length) return;

    var rootList = document.createElement("ul");
    var currentH2Item = null;

    headings.forEach(function (h) {
      var li = document.createElement("li");
      var a = document.createElement("a");
      a.href = "#" + h.id;
      a.textContent = h.textContent;
      li.appendChild(a);

      if (h.tagName === "H2") {
        rootList.appendChild(li);
        currentH2Item = li;
      } else if (currentH2Item) {
        var sub = currentH2Item.querySelector("ul");
        if (!sub) {
          sub = document.createElement("ul");
          currentH2Item.appendChild(sub);
        }
        sub.appendChild(li);
      } else {
        rootList.appendChild(li);
      }
    });

    toc.textContent = "";
    toc.appendChild(rootList);
  }

  // --- Mermaid + pan/zoom --------------------------------------------------

  function renderMermaid() {
    var nodes = document.querySelectorAll("pre.mermaid");
    if (!nodes.length) return;

    import(MERMAID_CDN)
      .then(function (mod) {
        var mermaid = mod.default;
        mermaid.initialize({
          startOnLoad: false,
          securityLevel: "strict",
          theme: "neutral"
        });
        return mermaid.run({ nodes: nodes }).then(function () {
          nodes.forEach(function (node) {
            var svg = node.querySelector("svg");
            if (svg) enablePanZoom(node, svg);
          });
        });
      })
      .catch(function () {
        // Offline or CDN unreachable: leave the diagram source visible.
        nodes.forEach(function (node) {
          node.classList.add("mermaid-offline");
        });
      });
  }

  function enablePanZoom(pre, svg) {
    var viewport = document.createElement("div");
    viewport.className = "diagram-viewport";
    pre.parentNode.insertBefore(viewport, pre);
    viewport.appendChild(svg);
    pre.remove();

    svg.style.transformOrigin = "0 0";
    svg.style.maxWidth = "none";

    var state = { x: 0, y: 0, k: 1 };
    var MIN_K = 0.2;
    var MAX_K = 8;

    function apply() {
      svg.style.transform =
        "translate(" + state.x + "px," + state.y + "px) scale(" + state.k + ")";
    }

    function reset() {
      state.x = 0;
      state.y = 0;
      state.k = 1;
      apply();
    }

    viewport.addEventListener(
      "wheel",
      function (ev) {
        ev.preventDefault();
        var rect = viewport.getBoundingClientRect();
        var mx = ev.clientX - rect.left;
        var my = ev.clientY - rect.top;
        var k2 = Math.min(
          MAX_K,
          Math.max(MIN_K, state.k * Math.exp(-ev.deltaY * 0.0015))
        );
        // Keep the point under the cursor fixed while scaling.
        state.x = mx - ((mx - state.x) * k2) / state.k;
        state.y = my - ((my - state.y) * k2) / state.k;
        state.k = k2;
        apply();
      },
      { passive: false }
    );

    var drag = null;
    viewport.addEventListener("pointerdown", function (ev) {
      drag = { px: ev.clientX, py: ev.clientY, x: state.x, y: state.y };
      viewport.classList.add("dragging");
      viewport.setPointerCapture(ev.pointerId);
    });
    viewport.addEventListener("pointermove", function (ev) {
      if (!drag) return;
      state.x = drag.x + (ev.clientX - drag.px);
      state.y = drag.y + (ev.clientY - drag.py);
      apply();
    });
    ["pointerup", "pointercancel"].forEach(function (type) {
      viewport.addEventListener(type, function () {
        drag = null;
        viewport.classList.remove("dragging");
      });
    });

    viewport.addEventListener("dblclick", reset);

    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "diagram-reset";
    btn.textContent = "⟲";
    btn.title = "表示をリセット";
    btn.addEventListener("click", reset);
    viewport.appendChild(btn);
  }
})();
