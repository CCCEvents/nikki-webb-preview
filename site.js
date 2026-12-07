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
  var here = location.pathname.split("/").pop() || "index.html";
  var head = document.querySelector("header.site-head");
  if (head) {
    var items = PAGES.map(function (p) {
      var cur = p.file === here ? ' aria-current="page"' : "";
      return '<li><a href="' + p.file + '"' + cur + ">" + p.label + "</a></li>";
    }).join("");
    head.insertAdjacentHTML("beforeend",
      '<button class="menu-btn" aria-expanded="false" aria-controls="menu">Menu</button>' +
      '<nav class="menu" id="menu" aria-label="Main"><ul>' + items + "</ul></nav>");
    var btn = head.querySelector(".menu-btn"), nav = head.querySelector("nav.menu");
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", open);
      btn.textContent = open ? "Close" : "Menu";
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
