// 홈 통합 검색: 검색창을 처음 누를 때 자료(search-data.js)를 받아 이름으로 찾는다
(function () {
  var q = document.getElementById("hs"), box = document.getElementById("hsr"), cur = -1, state = 0;
  if (!q) return;
  var norm = function (s) { return s.toLowerCase().replace(/[\s・·()「」!！]/g, ""); };
  function load() {
    if (state) return; state = 1;
    var s = document.createElement("script"); s.src = "assets/search-data.js?v=20261222";
    s.onload = function () { window.SRCH.forEach(function (r) { r.k = norm(r[1]); r.j = norm(r[2]); }); state = 2; run(); };
    s.onerror = function () { state = 0; msg("검색 자료를 불러오지 못했습니다. 다시 입력해 주세요."); };
    document.head.appendChild(s);
  }
  function open(on) { box.hidden = !on; q.setAttribute("aria-expanded", on ? "true" : "false"); }
  function msg(t) { box.textContent = ""; var p = document.createElement("p"); p.textContent = t; box.appendChild(p); open(true); }
  function row(r) {
    var a = document.createElement("a"); a.href = r[3]; a.setAttribute("role", "option");
    var pic = document.createElement("span"), mid = document.createElement("span"), kind = document.createElement("em"), b = document.createElement("b");
    if (/\.jpg$/.test(r[5])) { var im = document.createElement("img"); im.src = r[5]; im.alt = ""; pic.appendChild(im); }
    else { var i = document.createElement("i"); i.className = "ico " + (r[5] || "white-icon book-icon"); pic.appendChild(i); }
    b.textContent = r[1]; mid.appendChild(b);
    if (r[4] || r[2]) { var sm = document.createElement("small"); sm.textContent = r[4] || r[2]; mid.appendChild(sm); }
    kind.textContent = r[0]; a.appendChild(pic); a.appendChild(mid); a.appendChild(kind); return a;
  }
  function run() {
    var s = norm(q.value); cur = -1;
    if (!s) { open(false); return; }
    if (state !== 2) { load(); return; }
    var hit = [];
    window.SRCH.forEach(function (r, n) {
      var i = r.k.indexOf(s); if (i < 0 && r.j) i = r.j.indexOf(s) < 0 ? -1 : 50;
      if (i >= 0) hit.push([(r[0] === "몬스터" ? -12 : 0) + (r.k === s ? -100 : 0) + (i ? 40 : 0) + Math.min(r.k.length, 30), n, r]);
    });
    if (!hit.length) { msg("「" + q.value.trim() + "」 검색 결과가 없습니다. 이름의 일부만 입력해 보세요."); return; }
    hit.sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; });
    // 한 분류가 목록을 다 차지하지 않게 분류마다 먼저 6개까지
    var per = {}, first = [], rest = [];
    hit.forEach(function (h) { var k = h[2][0]; per[k] = (per[k] || 0) + 1; (per[k] <= 6 ? first : rest).push(h[2]); });
    box.textContent = ""; first.concat(rest).slice(0, 40).forEach(function (r) { box.appendChild(row(r)); });
    box.scrollTop = 0; open(true);
  }
  q.addEventListener("focus", function () { load(); if (q.value) run(); });
  q.addEventListener("input", run);
  q.addEventListener("keydown", function (e) {
    var a = box.querySelectorAll("a");
    if (e.key === "Escape") { open(false); return; }
    if (e.isComposing || box.hidden || !a.length) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault(); if (a[cur]) a[cur].classList.remove("cur");
      cur = (cur + (e.key === "ArrowDown" ? 1 : -1) + a.length) % a.length; a[cur].classList.add("cur"); a[cur].scrollIntoView({ block: "nearest" });
    } else if (e.key === "Enter") { e.preventDefault(); (a[cur] || a[0]).click(); }
  });
  document.addEventListener("click", function (e) { if (!e.target.closest(".find")) open(false); });
})();
