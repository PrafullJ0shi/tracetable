(function () {
  "use strict";
  var bank = [], cur = null, solved = 0, level = 1, revealed = false;
  var $ = function (id) { return document.getElementById(id); };
  var params = new URLSearchParams(location.hash.slice(1));

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]; }); }

  // expected cumulative variable state after each row
  function expand(p) {
    var env = {}, out = [];
    p.rows.forEach(function (r) {
      Object.keys(r[1]).forEach(function (k) { env[k] = r[1][k]; });
      var o = {}; Object.keys(env).forEach(function (k) { o[k] = String(env[k]); });
      out.push({ line: r[0], vars: o, print: r[2].replace(/\n$/, "") });
    });
    return out;
  }

  function pick(lv, id) {
    var list = bank.filter(function (p) { return p.level === lv; });
    if (id) { var f = bank.filter(function (p) { return p.id === id; })[0]; if (f) return f; }
    var next;
    do { next = list[Math.floor(Math.random() * list.length)]; } while (list.length > 1 && cur && next.id === cur.id);
    return next;
  }

  function show(p) {
    cur = p; revealed = false; cur.exp = expand(p);
    level = p.level;
    document.querySelector('input[name=level][value="' + level + '"]').checked = true;
    $("pid").textContent = "Program " + p.id + " (" + p.rows.length + " steps)";
    $("feedback").textContent = "";
    var ol = $("code"); ol.innerHTML = "";
    p.code.forEach(function (t, i) {
      var li = document.createElement("li");
      li.id = "L" + (i + 1);
      li.innerHTML = '<span class="n">' + (i + 1) + '</span><span class="g" aria-hidden="true"></span><span>' + esc(t) + "</span>";
      ol.appendChild(li);
    });
    var t = $("table"), h = "<thead><tr><th scope=col>Step</th><th scope=col>Line</th>";
    p.vars.forEach(function (v) { h += "<th scope=col>" + esc(v) + "</th>"; });
    h += "<th scope=col>Printed</th></tr></thead><tbody>";
    p.exp.forEach(function (r, i) {
      h += "<tr><th scope=row class=fix>" + (i + 1) + "</th><td class=fix>" + r.line + "</td>";
      p.vars.forEach(function (v) {
        h += '<td><input type="text" autocomplete="off" autocapitalize="off" spellcheck="false" inputmode="text" data-r="' + i + '" data-v="' + esc(v) +
          '" aria-label="Step ' + (i + 1) + ', line ' + r.line + ', value of ' + esc(v) + ' after the step"></td>';
      });
      h += '<td class="out"><input type="text" autocomplete="off" spellcheck="false" data-r="' + i + '" data-v="@print" aria-label="Step ' + (i + 1) + ', line ' + r.line + ', text printed by this step"></td></tr>';
    });
    t.innerHTML = h + "</tbody>";
    $("tt").querySelectorAll("input").forEach(function (inp) {
      inp.addEventListener("focus", function () { mark(+inp.dataset.r); });
    });
    mark(-1);
    history.replaceState(null, "", "#p=" + p.id);
  }

  function mark(r) {
    document.querySelectorAll("#code li").forEach(function (li) { li.classList.remove("cur"); li.querySelector(".g").textContent = ""; });
    if (r < 0) return;
    var li = $("L" + cur.exp[r].line);
    if (li) { li.classList.add("cur"); li.querySelector(".g").textContent = ">"; }
  }

  function expected(r, v) { return v === "@print" ? cur.exp[r].print : (cur.exp[r].vars[v] || ""); }

  function fill(wrongFrom) {
    var used = false;
    $("tt").querySelectorAll("input").forEach(function (inp) {
      var r = +inp.dataset.r, v = inp.dataset.v, e = expected(r, v);
      if (wrongFrom !== undefined && r === wrongFrom && v !== "@print" && e !== "" && !used) {
        used = true; inp.value = String(+e - 2);
      } else inp.value = e;
    });
  }

  function check() {
    var first = null, bad = 0, total = 0;
    $("tt").querySelectorAll("td").forEach(function (td) { td.classList.remove("bad", "good"); });
    $("tt").querySelectorAll("input").forEach(function (inp) {
      var r = +inp.dataset.r, v = inp.dataset.v, e = expected(r, v);
      var ok = inp.value.trim() === e;
      total++;
      inp.removeAttribute("aria-invalid");
      var base = inp.getAttribute("aria-label").replace(/ \(wrong\)$/, "");
      inp.setAttribute("aria-label", base);
      if (!ok) {
        bad++; inp.setAttribute("aria-invalid", "true"); inp.setAttribute("aria-label", base + " (wrong)");
        inp.parentNode.classList.add("bad");
        if (!first || r < first.r) first = { r: r, v: v, got: inp.value.trim(), exp: e };
      } else inp.parentNode.classList.add("good");
    });
    var fb = $("feedback");
    if (!bad) { solved++; $("solved").textContent = "Solved this visit: " + solved; fb.innerHTML = "All " + total + " cells are right. Press New program for another."; return; }
    fb.innerHTML = explain(first) + " " + bad + " of " + total + " cells are wrong in total.";
    var el = $("tt").querySelector('input[data-r="' + first.r + '"][data-v="' + first.v.replace(/"/g, '\\"') + '"]'); if (el) el.focus();
  }

  function explain(f) {
    var r = f.r, row = cur.exp[r], text = cur.code[row.line - 1].trim();
    var prev = r > 0 ? cur.exp[r - 1].vars : {};
    var before = Object.keys(prev).map(function (k) { return k + " = " + prev[k]; }).join(", ");
    var s = "<strong>Step " + (r + 1) + " is wrong</strong> (line " + row.line + ": <code>" + esc(text) + "</code>). ";
    if (f.v === "@print") {
      s += f.exp === "" ? "This step prints nothing, but you wrote " + esc(JSON.stringify(f.got)) + "." : "This step prints <code>" + esc(f.exp) + "</code>; you wrote " + esc(JSON.stringify(f.got)) + ".";
      return s;
    }
    if (before) s += "Before it runs: " + esc(before) + ". ";
    var changed = cur.rows[r][1];
    if (Object.prototype.hasOwnProperty.call(changed, f.v)) s += "After it, <code>" + esc(f.v) + "</code> is <code>" + esc(f.exp) + "</code>";
    else s += "<code>" + esc(f.v) + "</code> is not changed by this step, so it is " + (f.exp === "" ? "still empty" : "<code>" + esc(f.exp) + "</code>");
    return s + "; you wrote " + (f.got === "" ? "nothing" : "<code>" + esc(f.got) + "</code>") + ".";
  }

  $("tt").addEventListener("submit", function (e) { e.preventDefault(); check(); });
  $("reveal").addEventListener("click", function () { fill(); revealed = true; check(); $("feedback").textContent = "Answer shown. Every cell is filled in; read down the rows and see how each step follows from the one before."; });
  $("next").addEventListener("click", function () { show(pick(level)); $("table").querySelector("input").focus(); });
  document.querySelectorAll("input[name=level]").forEach(function (r) {
    r.addEventListener("change", function () { level = +r.value; show(pick(level)); });
  });

  fetch("bank.json").then(function (r) { return r.json(); }).then(function (b) {
    bank = b;
    var id = params.get("p");
    show(pick(level, id));
    var d = params.get("demo");
    if (d === "wrong") { fill(+params.get("at") || 2); check(); }
    if (d === "right") { fill(); check(); }
    var sc = params.get("scroll"); if (sc && $(sc)) setTimeout(function () { $(sc).scrollIntoView(); }, 50);
    if (d === "partial") { fill(); document.querySelectorAll("#tt input").forEach(function (i) { if (+i.dataset.r > 3) i.value = ""; }); mark(3); }
  }).catch(function () { $("feedback").textContent = "Could not load the program bank. Reload the page once while online."; });

  if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(function () {});
})();
