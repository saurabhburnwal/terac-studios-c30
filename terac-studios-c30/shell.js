/* Terac Studios 01 · shared site shell: one header, previous/next track links and footer on every page.
   Skipped for Motion's ?render export, product ?shot / ?full screenshot modes, and when embedded in a frame. */
(function () {
  var q = new URLSearchParams(location.search);
  if (q.has("render") || q.has("shot") || q.has("full") || window.top !== window) return;

  var TRACKS = [
    { id: "product", label: "Product", href: "/product/" },
    { id: "brand", label: "Brand", href: "/brand/" },
    { id: "merch", label: "Merch", href: "/merch/" },
    { id: "motion", label: "Motion", href: "/motion/" },
    { id: "3d", label: "3D renders", href: "/3d/renders.html" }
  ];
  var p = location.pathname.replace(/index\.html$/, "");
  var cur = p === "/" || p === "" ? "home" : p.indexOf("/gallery") === 0 ? "gallery" : (TRACKS.filter(function (t) { return p.indexOf("/" + t.id + "/") === 0 || p === "/" + t.id; })[0] || {}).id || "other";
  var isProduct = cur === "product";
  var idx = TRACKS.map(function (t) { return t.id; }).indexOf(cur);

  var css = ".ts-bar{position:sticky;top:0;z-index:1000;background:rgba(247,246,242,.92);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-bottom:1px solid #1111111a;font:500 15px Geist,system-ui,sans-serif;color:#111}" +
    ".ts-in{max-width:1500px;margin:0 auto;height:" + (isProduct ? 52 : 64) + "px;padding:0 24px;display:flex;align-items:center;gap:24px}" +
    ".ts-brand{display:flex;align-items:center;gap:10px;text-decoration:none;color:inherit}.ts-brand img{height:" + (isProduct ? 22 : 26) + "px;display:block}" +
    ".ts-pill{font-size:12px;font-weight:600;color:#55544F;border-left:1px solid #1111112e;padding-left:10px}" +
    ".ts-nav{display:flex;align-items:stretch;gap:4px;margin:0 auto;height:100%}" +
    ".ts-nav a{display:flex;align-items:center;padding:0 14px;text-decoration:none;color:#4A4A4A;font-weight:600;font-size:14.5px;position:relative;transition:color .2s}" +
    ".ts-nav a:hover{color:#111}.ts-nav a[aria-current=page]{color:#0A06F7}.ts-nav a[aria-current=page]::after{content:'';position:absolute;left:14px;right:14px;bottom:0;height:3px;border-radius:3px 3px 0 0;background:#0A06F7}" +
    ".ts-idx{display:inline-flex;align-items:center;gap:8px;height:40px;padding:0 16px;border-radius:999px;border:1px solid #1111112e;background:#fff;color:#111;font-weight:600;font-size:14px;text-decoration:none;white-space:nowrap;transition:background .2s}.ts-idx:hover{background:#F1EFEA}" +
    ".ts-idx[aria-current=page]{color:#0A06F7;border-color:#0A06F7}" +
    ".ts-tog{display:none;margin-left:auto;height:40px;padding:0 14px;border-radius:12px;border:0;background:#E6E8FD;color:#0A06F7;font:600 14px Geist,system-ui,sans-serif;align-items:center;gap:6px;cursor:pointer}" +
    ".ts-panel{display:none;border-top:1px solid #1111111a;background:#F7F6F2;padding:8px 16px 14px}.ts-panel a{display:flex;align-items:center;height:48px;text-decoration:none;color:#111;font-weight:600;border-bottom:1px solid #1111110f}.ts-panel a[aria-current=page]{color:#0A06F7}.ts-panel.open{display:block}" +
    ".ts-foot{background:#E7E6E1;border-top:1px solid #11111114;font:500 14px Geist,system-ui,sans-serif;color:#111;padding:28px 24px 26px}" +
    ".ts-foot .in{max-width:1400px;margin:0 auto}.ts-pn{display:grid;grid-template-columns:1fr auto 1fr;gap:16px;align-items:stretch}" +
    ".ts-pn a.c{display:flex;align-items:center;gap:14px;min-height:76px;padding:12px 22px;background:#fff;border:1px solid #1111111f;border-radius:14px;text-decoration:none;color:#111;transition:transform .24s cubic-bezier(.2,.8,.2,1),box-shadow .24s}" +
    ".ts-pn a.c:hover{transform:translateY(-2px);box-shadow:0 10px 24px #0000000f}.ts-pn a.c.n{justify-content:flex-end;text-align:right}.ts-pn small{display:block;font-size:11px;font-weight:700;letter-spacing:1.3px;color:#55544F;text-transform:uppercase}.ts-pn b{display:block;font-size:22px;letter-spacing:-.6px}.ts-pn svg{color:#0A06F7;flex:none}" +
    ".ts-pn .mid{display:flex;align-items:center;justify-content:center;color:#0A06F7;font-weight:600;text-decoration:none;padding:0 8px}.ts-pn .mid:hover{text-decoration:underline}" +
    ".ts-pn .sp{display:block}.ts-meta{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-top:22px;padding-top:18px;border-top:1px solid #1111111f;font-size:13px;color:#55544F}.ts-meta a{color:#0A06F7;font-weight:600;text-decoration:none}.ts-meta a:hover{text-decoration:underline}" +
    ".ts-bar a:focus-visible,.ts-foot a:focus-visible,.ts-tog:focus-visible{outline:2px solid #0A06F7;outline-offset:2px}" +
    "@media (max-width:860px){.ts-nav{display:none}.ts-tog{display:inline-flex}.ts-idx{display:none}.ts-in{padding:0 16px;gap:12px}.ts-pn{grid-template-columns:1fr}.ts-pn .mid{order:3;min-height:44px}.ts-pn a.c.n{justify-content:space-between;text-align:left;flex-direction:row-reverse}}" +
    "@media (prefers-reduced-motion:reduce){.ts-pn a.c{transition:none}}";
  var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);

  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;"); }
  var arrowR = '<svg width="18" height="16" viewBox="0 0 18 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1 8h15m-6-6 6 6-6 6"/></svg>';
  var arrowL = '<svg width="18" height="16" viewBox="0 0 18 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17 8H2m6-6-6 6 6 6"/></svg>';
  function link(href, label, on) { return '<a href="' + href + '"' + (on ? ' aria-current="page"' : "") + ">" + esc(label) + "</a>"; }
  var links = link("/", "All work", cur === "home") + TRACKS.map(function (t) { return link(t.href, t.label, t.id === cur); }).join("");
  var curLabel = cur === "home" ? "All work" : cur === "gallery" ? "Submission index" : idx > -1 ? TRACKS[idx].label : "Tracks";

  var bar = document.createElement("div"); bar.className = "ts-bar"; bar.id = "tsBar";
  bar.innerHTML = '<div class="ts-in"><a class="ts-brand" href="/" aria-label="Terac Studios 01, All work"><img src="/wordmark-light.svg" alt="Terac"><span class="ts-pill">Studios 01</span></a>' +
    '<div class="ts-nav" role="navigation" aria-label="Tracks">' + links + "</div>" +
    '<a class="ts-idx" href="/gallery.html"' + (cur === "gallery" ? ' aria-current="page"' : "") + ">Submission index " + arrowR + "</a>" +
    '<button class="ts-tog" id="tsTog" aria-expanded="false" aria-controls="tsPanel">' + esc(curLabel) + ' <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></button></div>' +
    '<div class="ts-panel" id="tsPanel" role="navigation" aria-label="All pages">' + links + link("/gallery.html", "Submission index", cur === "gallery") + "</div>";

  function prevNext() {
    var prev, next, mid = cur === "home" ? "<span></span>" : '<a class="mid" href="/">All work</a>';
    if (cur === "home") { prev = null; next = { href: "/product/", k: "Start with", l: "Product" }; }
    else if (cur === "gallery") { prev = { href: "/", k: "Back to", l: "All work" }; next = { href: "/product/", k: "Revisit", l: "Product" }; }
    else if (idx > -1) {
      prev = idx === 0 ? { href: "/", k: "Back to", l: "All work" } : { href: TRACKS[idx - 1].href, k: "Previous track", l: TRACKS[idx - 1].label };
      next = idx === TRACKS.length - 1 ? { href: "/gallery.html", k: "Open", l: "Submission index" } : { href: TRACKS[idx + 1].href, k: "Next track", l: TRACKS[idx + 1].label };
    }
    function card(o, cls, icon, left) { return o ? '<a class="c ' + cls + '" href="' + o.href + '">' + (left ? icon : "") + "<span><small>" + o.k + "</small><b>" + esc(o.l) + "</b></span>" + (left ? "" : icon) + "</a>" : '<span class="sp"></span>'; }
    return '<div class="ts-pn">' + card(prev, "p", arrowL, true) + mid + card(next, "n", arrowR, false) + "</div>";
  }
  var foot = document.createElement("footer"); foot.className = "ts-foot"; foot.id = "tsFoot";
  foot.innerHTML = '<div class="in">' + (cur === "other" ? "" : prevNext()) + '<div class="ts-meta"><span>Terac Studios 01 · SAURABH C30</span><span>Design concept · Demo data</span><a href="/gallery.html">Submission index</a></div></div>';

  function mount() {
    var old = document.querySelector("body > header, body > .topbar");
    if (old && !isProduct) old.remove();
    document.body.insertBefore(bar, document.body.firstChild);
    document.body.appendChild(foot);
    var h = bar.offsetHeight; document.documentElement.style.setProperty("--shell-h", h + "px");
    var tog = document.getElementById("tsTog"), pn = document.getElementById("tsPanel");
    tog.addEventListener("click", function () { var o = pn.classList.toggle("open"); tog.setAttribute("aria-expanded", o); document.documentElement.style.setProperty("--shell-h", bar.offsetHeight + "px"); });
    addEventListener("resize", function () { document.documentElement.style.setProperty("--shell-h", bar.offsetHeight + "px"); });
  }
  if (document.body) mount(); else addEventListener("DOMContentLoaded", mount);
})();
