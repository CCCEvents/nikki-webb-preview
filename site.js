/* ==========================================================================
   NIKKI WEBB — small helper script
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
    btn.textContent = open ? "Close" : "Menu";
    if (open) {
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
      '<button type="button" class="menu-btn" aria-expanded="false" aria-controls="menu">Menu</button>' +
      '<nav class="menu" id="menu" aria-label="Main"><ul>' + items + "</ul></nav>");
    btn = head.querySelector(".menu-btn");
    nav = head.querySelector("nav.menu");
    btn.addEventListener("click", function () {
      setOpen(!nav.classList.contains("open"));
    });
    nav.querySelectorAll("a").forEach(function (a) {
      a.addEventListener("click", function () {
        setOpen(false);
      });
    });
    document.addEventListener("keydown", function (e) {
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
      document.querySelectorAll(".work").forEach(function (w) {
        var show = f === "all" || (w.getAttribute("data-cat") || "").indexOf(f) !== -1;
        w.classList.toggle("hide", !show);
      });
    });
  });
})();
