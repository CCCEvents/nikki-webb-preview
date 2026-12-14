/* ==========================================================================
   NIKKI LEE — small helper script
   1) Builds the menu on every page (edit the PAGES list below to rename a page)
   2) Opens/closes the phone menu
   3) Makes the filter buttons on the Artwork page work
   ========================================================================== */

/* ---- MENU: edit names here. "file" must match the page's file name. ---- */
var PAGES = [
  { file: "index.html",    label: "Home" },
  { file: "artwork.html",  label: "Artwork" },
  { file: "projects.html", label: "Projects" },
  { file: "workshops.html",label: "Workshops" },
  { file: "other-work.html", label: "Other work" },
  { file: "about.html",    label: "About" },
  { file: "cv.html",       label: "CV" },
  { file: "contact.html",  label: "Contact" }
];

(function () {
  var here = (location.pathname.split("/").pop() || "index.html");
  if (here.indexOf(".html") === -1 && here !== "") {
    /* trailing directory on GitHub Pages, e.g. /nikki-webb-preview/ */
    here = "index.html";
  } else if (here === "") {
    here = "index.html";
  }
  var head = document.querySelector("header.site-head");
  var nav, btn, scrollY = 0;

  function setOpen(open) {
    if (!nav || !btn) return;
    nav.classList.toggle("open", open);
    document.body.classList.toggle("menu-open", open);
    btn.setAttribute("aria-expanded", open ? "true" : "false");
    btn.setAttribute("aria-label", open ? "Close menu" : "Menu");
    if (open) {
      btn.focus({ preventScroll: true });
      scrollY = window.scrollY || window.pageYOffset || 0;
      document.body.style.top = "-" + scrollY + "px";
    } else {
      document.body.style.top = "";
      window.scrollTo(0, scrollY);
    }
  }

  if (head) {
    var items = PAGES.map(function (p) {
      var cur = p.file === here ? ' aria-current="page"' : "";
      return '<li><a href="' + p.file + '"' + cur + ">" + p.label + "</a></li>";
    }).join("");
    head.insertAdjacentHTML("beforeend",
      '<button type="button" class="menu-btn" aria-expanded="false" aria-controls="menu" aria-label="Menu">' +
      '<span class="menu-label" aria-hidden="true">Menu</span>' +
      '<span class="x-icon" aria-hidden="true"></span></button>' +
      '<nav class="menu" id="menu" aria-label="Main"><ul>' + items + "</ul></nav>");
    btn = head.querySelector(".menu-btn");
    nav = head.querySelector("nav.menu");
    btn.addEventListener("click", function () {
      setOpen(!nav.classList.contains("open"));
    });
    window.addEventListener("resize", function () {
      if (window.innerWidth > 860 && nav.classList.contains("open")) setOpen(false);
    });
    nav.querySelectorAll("a").forEach(function (a) {
      a.addEventListener("click", function () {
        setOpen(false);
      });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Tab" && nav.classList.contains("open")) {
        var f = [btn].concat(Array.prototype.slice.call(nav.querySelectorAll("a")));
        var i = f.indexOf(document.activeElement);
        if (e.shiftKey && i <= 0) { e.preventDefault(); f[f.length - 1].focus(); }
        else if (!e.shiftKey && (i === f.length - 1 || i === -1)) { e.preventDefault(); f[0].focus(); }
      }
      if (e.key === "Escape" && nav.classList.contains("open")) {
        setOpen(false);
        btn.focus();
      }
    });
  }

  var buttons = document.querySelectorAll(".filters button");
  buttons.forEach(function (b) {
    b.addEventListener("click", function () {
      buttons.forEach(function (x) { x.classList.remove("on"); });
      b.classList.add("on");
      var f = b.getAttribute("data-filter");
      /* Only the main artwork list is filtered; Recent work and Work in progress stay visible. */
      document.querySelectorAll(".works:not(.recent-works) .work").forEach(function (w) {
        var show = f === "all" || (w.getAttribute("data-cat") || "").indexOf(f) !== -1;
        w.classList.toggle("hide", !show);
      });
    });
  });
})();


/* ---------- Click-to-enlarge lightbox ---------- */
(function () {
  var box = document.createElement("div");
  box.id = "lightbox";
  box.style.display = "none"; /* hidden until opened, even if the stylesheet fails */
  box.setAttribute("role", "dialog");
  box.setAttribute("aria-modal", "true");
  box.innerHTML = '<button type="button" class="lb-x" aria-label="Close">×</button><div class="lb-main"></div><div class="lb-thumbs" hidden></div>';
  document.body.appendChild(box);
  var main = box.querySelector(".lb-main");
  var thumbs = box.querySelector(".lb-thumbs");
  var lastFocus = null;

  function close() {
    box.classList.remove("open");
    box.style.display = "none";
    main.innerHTML = "";
    thumbs.innerHTML = "";
    thumbs.hidden = true;
    document.body.style.overflow = "";
    if (lastFocus) lastFocus.focus();
  }
  function show(src, alt, group) {
    main.innerHTML = "";
    var img = document.createElement("img");
    img.src = src;
    img.alt = alt || "";
    main.appendChild(img);
    thumbs.innerHTML = "";
    if (group && group.length > 1) {
      thumbs.hidden = false;
      group.forEach(function (s) {
        var b = document.createElement("button");
        b.type = "button";
        if (s === src) b.className = "on";
        b.innerHTML = '<img src="' + s + '" alt="">';
        b.addEventListener("click", function () { show(s, alt, group); });
        thumbs.appendChild(b);
      });
    } else {
      thumbs.hidden = true;
    }
  }
  function openFrom(el) {
    var img = el.tagName === "IMG" ? el : el.querySelector("img");
    if (!img || !img.getAttribute("src")) return;
    var group = [];
    var wrap = el.closest(".work, .card, .collage, .pic-group");
    if (wrap) {
      wrap.querySelectorAll("img").forEach(function (i) {
        if (i.getAttribute("src")) group.push(i.getAttribute("src"));
      });
    }
    lastFocus = document.activeElement;
    show(img.getAttribute("src"), img.alt, group);
    box.classList.add("open");
    box.style.display = "";
    document.body.style.overflow = "hidden";
    box.querySelector(".lb-x").focus();
  }

  document.addEventListener("click", function (e) {
    if (e.target.closest(".lb-x") || (e.target === box)) { close(); return; }
    var hit = e.target.closest(".ph > img, .extras img");
    if (hit) { e.preventDefault(); openFrom(hit); }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && box.classList.contains("open")) close();
  });
})();
