/* La storia infinita — piccoli comportamenti facoltativi.
   Senza JavaScript il sito resta completo: questi sono solo arricchimenti. */

/* Tema: chiaro, scuro o come il sistema. La scelta resta in questo browser. */
(function () {
  var root = document.documentElement;
  var gruppo = document.querySelector(".tema");
  if (!gruppo) return;
  var pulsanti = gruppo.querySelectorAll("button");
  var meta = document.querySelectorAll('meta[name="theme-color"]');
  var colori = { light: "#f4efe3", dark: "#111816" };

  function applica(tema) {
    var forzato = tema === "light" || tema === "dark";
    if (forzato) root.setAttribute("data-theme", tema);
    else root.removeAttribute("data-theme");
    pulsanti.forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-tema") === (forzato ? tema : "auto")));
    });
    meta.forEach(function (m) {
      var scuro = (m.getAttribute("media") || "").indexOf("dark") > -1;
      m.setAttribute("content", forzato ? colori[tema] : (scuro ? colori.dark : colori.light));
    });
  }
  var salvato = null;
  try { salvato = localStorage.getItem("tema"); } catch (e) {}
  applica(salvato);
  gruppo.hidden = false;
  pulsanti.forEach(function (b) {
    b.addEventListener("click", function () {
      var tema = b.getAttribute("data-tema");
      try {
        if (tema === "auto") localStorage.removeItem("tema");
        else localStorage.setItem("tema", tema);
      } catch (e) {}
      applica(tema);
    });
  });
})();

/* Menu della testata su telefono: sfumatura a destra e voce corrente in vista. */
(function () {
  var nav = document.querySelector(".testata nav");
  if (!nav) return;
  function aggiorna() {
    var scorre = nav.scrollWidth > nav.clientWidth + 1;
    nav.classList.toggle("scorre", scorre);
    nav.classList.toggle("fine", scorre && nav.scrollLeft + nav.clientWidth >= nav.scrollWidth - 2);
  }
  var corrente = nav.querySelector("a[aria-current]");
  if (corrente && nav.scrollWidth > nav.clientWidth) {
    var destra = corrente.offsetLeft + corrente.offsetWidth - nav.clientWidth + 24;
    if (destra > 0) nav.scrollLeft = destra;
  }
  aggiorna();
  nav.addEventListener("scroll", aggiorna, { passive: true });
  window.addEventListener("resize", aggiorna);

  /* striscia dell'alfabeto: porta in vista la lettera corrente */
  var striscia = document.querySelector(".striscia");
  var lettera = striscia && striscia.querySelector("[aria-current]");
  if (lettera) striscia.scrollLeft = lettera.offsetLeft - striscia.clientWidth / 2;
})();

/* La porta a vetri: un tocco gira la scritta per leggerla da fuori. */
(function () {
  var vetrina = document.querySelector(".vetrina");
  if (!vetrina) return;
  var b = vetrina.querySelector("button");
  if (!b) return;
  b.hidden = false;
  b.addEventListener("click", function () {
    var girata = vetrina.classList.toggle("girata");
    b.setAttribute("aria-pressed", String(girata));
  });
})();

/* Capitoli: evidenzia un solo mondo, come se si leggesse un inchiostro alla volta. */
(function () {
  var filtro = document.querySelector(".filtro-mondi");
  if (!filtro) return;
  var articolo = filtro.closest("article");
  var pulsanti = filtro.querySelectorAll("button");
  filtro.hidden = false;
  pulsanti.forEach(function (b) {
    b.addEventListener("click", function () {
      var m = b.getAttribute("data-mondo");
      articolo.classList.toggle("solo-fantasia", m === "fantasia");
      articolo.classList.toggle("solo-soffitta", m === "soffitta");
      pulsanti.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
    });
  });
})();

/* Personaggi: ricerca per nome e filtro per gruppo. */
(function () {
  var cerca = document.querySelector(".cerca");
  if (!cerca) return;
  var campo = cerca.querySelector("input");
  var pulsanti = cerca.querySelectorAll("button");
  var gruppi = document.querySelectorAll(".gruppo-personaggi");
  var vuoto = document.querySelector(".nessuno");
  var gruppoScelto = "tutti";
  cerca.hidden = false;

  function normalizza(s) {
    return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  }
  function filtra() {
    var q = normalizza(campo.value.trim());
    var visibili = 0;
    gruppi.forEach(function (g) {
      var nelGruppo = gruppoScelto === "tutti" || g.id === gruppoScelto;
      var quanti = 0;
      g.querySelectorAll(".scheda").forEach(function (s) {
        var ok = nelGruppo && (!q || normalizza(s.textContent).indexOf(q) > -1);
        s.hidden = !ok;
        if (ok) quanti++;
      });
      g.hidden = quanti === 0;
      visibili += quanti;
    });
    if (vuoto) vuoto.hidden = visibili > 0;
  }
  campo.addEventListener("input", filtra);
  pulsanti.forEach(function (b) {
    b.addEventListener("click", function () {
      gruppoScelto = b.getAttribute("data-gruppo");
      pulsanti.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      filtra();
    });
  });
})();

/* Atlante: Fantàsia scena per scena (film) o capitolo per capitolo (libro). */
(function () {
  var quadro = document.querySelector(".atlante-quadro");
  if (!quadro) return;
  var dati;
  try { dati = JSON.parse(document.getElementById("dati-atlante").textContent); } catch (e) { return; }
  var comandi = document.querySelector(".atlante-comandi");
  var cursore = comandi.querySelector("input");
  var stato = comandi.querySelector(".atlante-stato");
  var scheda = quadro.querySelector(".scheda-luogo");
  var svg = quadro.querySelector("svg");
  var tappe = svg.querySelectorAll(".tappa");
  var vie = svg.querySelectorAll(".via[data-cap]");
  var macchie = svg.querySelectorAll(".velo .macchia");
  var buio = svg.querySelector(".velo .buio");
  var granello = svg.querySelector(".granello");
  var tuttoAt = dati.tutto, nulla = dati.nulla;
  comandi.hidden = false;

  function mostra(c) {
    var tutto = c === tuttoAt;
    var et = dati.etichette[c];
    stato.innerHTML = (et ? "<strong>" + et + "</strong>" : "") + (dati.stati[c] || "");
    cursore.setAttribute("aria-valuetext", dati.nomi[c] || String(c));
    tappe.forEach(function (t) {
      var esiste = +t.getAttribute("data-esiste"), dal = +t.getAttribute("data-dal");
      var al = +t.getAttribute("data-al"), rinasce = +t.getAttribute("data-rinasce");
      var presente = tutto || (c >= esiste && (c <= al || c >= rinasce));
      var visitato = tutto || c >= dal;
      t.classList.toggle("nascosto", !presente);
      t.classList.toggle("spento", presente && !visitato);
    });
    vie.forEach(function (v) {
      var cap = +v.getAttribute("data-cap"), fine = +v.getAttribute("data-fine");
      v.classList.toggle("nascosto", !tutto && (c < cap || c > fine));
    });
    // il Nulla cresce dentro il suo intervallo; poi resta solo un granello di sabbia
    var k = c >= nulla[0] && c <= nulla[1] ? (c - nulla[0]) / (nulla[1] - nulla[0]) : -1;
    macchie.forEach(function (m) {
      var r0 = +m.getAttribute("data-r0"), r1 = +m.getAttribute("data-r1");
      m.setAttribute("r", k < 0 ? "0" : String(Math.round(r0 + (r1 - r0) * k)));
    });
    buio.style.opacity = dati.buio.indexOf(c) >= 0 ? "0.96" : "0";
    granello.style.opacity = dati.granello.indexOf(c) >= 0 ? "1" : "0";
    if (scheda) { scheda.hidden = true; tappe.forEach(function (t) { t.classList.remove("attiva"); }); }
  }
  cursore.addEventListener("input", function () { mostra(+cursore.value); });
  mostra(+cursore.value);

  function apri(t) {
    tappe.forEach(function (x) { x.classList.toggle("attiva", x === t); });
    scheda.innerHTML = "<b>" + t.getAttribute("data-nome") + "</b>" + t.getAttribute("data-testo") +
      ' <a href="#' + t.getAttribute("data-id") + '">Più sotto</a>';
    scheda.hidden = false;
  }
  svg.addEventListener("click", function (e) {
    if (!e.target.closest(".tappa")) {
      scheda.hidden = true;
      tappe.forEach(function (t) { t.classList.remove("attiva"); });
    }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !scheda.hidden) scheda.hidden = true;
  });
  tappe.forEach(function (t) {
    t.setAttribute("tabindex", "0");
    t.setAttribute("role", "button");
    t.addEventListener("click", function () { apri(t); });
    t.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); apri(t); }
    });
  });
})();

/* La via dei desideri: i ricordi si spengono man mano che si scende. */
(function () {
  var gradini = document.querySelectorAll(".gradino[data-perde], .gradino[data-ritrova]");
  var memoria = document.querySelector(".memoria");
  if (!gradini.length || !memoria || !("IntersectionObserver" in window)) return;
  var ricordi = memoria.querySelectorAll("li[data-ricordo]");
  var contatore = memoria.querySelector(".quanti");
  var attivo = -1;

  function aggiorna(indice) {
    if (indice === attivo) return;
    attivo = indice;
    var persi = {}, ritrovati = false;
    gradini.forEach(function (g, i) {
      g.classList.toggle("attivo", i === indice);
      if (i > indice) return;
      (g.getAttribute("data-perde") || "").split(" ").forEach(function (r) { if (r) persi[r] = true; });
      if (g.hasAttribute("data-ritrova")) ritrovati = true;
    });
    var restano = 0;
    ricordi.forEach(function (li) {
      var perso = !!persi[li.getAttribute("data-ricordo")];
      li.classList.toggle("perso", perso && !ritrovati);
      li.classList.toggle("ritrovato", ritrovati);
      if (!perso || ritrovati) restano++;
    });
    if (contatore) contatore.textContent = restano + " su " + ricordi.length;
  }
  var visibili = new Map();
  var oss = new IntersectionObserver(function (voci) {
    voci.forEach(function (v) { visibili.set(v.target, v.isIntersecting); });
    var ultimo = -1;
    gradini.forEach(function (g, i) { if (visibili.get(g)) ultimo = i; });
    if (ultimo === -1) {
      // nessun gradino in vista: se siamo sotto l'ultimo, conta tutti
      var r = gradini[gradini.length - 1].getBoundingClientRect();
      ultimo = r.bottom < 0 ? gradini.length - 1 : (gradini[0].getBoundingClientRect().top > window.innerHeight ? -1 : attivo);
    }
    aggiorna(ultimo);
  }, { rootMargin: "-35% 0px -45% 0px" });
  gradini.forEach(function (g) { oss.observe(g); });
})();

/* Il Nulla: le parole spariscono una alla volta; un nome le fa tornare. */
(function () {
  var demo = document.querySelector(".nulla-demo");
  if (!demo) return;
  var testo = demo.querySelector("p");
  var pulsante = demo.querySelector("button");
  var ridotto = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  // avvolge ogni parola in uno span
  testo.innerHTML = testo.textContent.trim().split(/\s+/).map(function (p) {
    return '<span class="parola">' + p + "</span>";
  }).join(" ");
  var parole = Array.prototype.slice.call(testo.querySelectorAll(".parola"));
  var timer = null;
  pulsante.hidden = false;

  function ferma() { if (timer) { clearInterval(timer); timer = null; } }
  pulsante.addEventListener("click", function () {
    var inCorso = pulsante.getAttribute("data-stato") === "nulla";
    ferma();
    if (inCorso) {
      parole.forEach(function (p) { p.classList.remove("svanita"); });
      pulsante.textContent = "Lascia avanzare il Nulla";
      pulsante.setAttribute("data-stato", "");
      return;
    }
    pulsante.textContent = "Fiordiluna! (ridai un nome)";
    pulsante.setAttribute("data-stato", "nulla");
    var restanti = parole.slice().sort(function () { return Math.random() - 0.5; });
    if (ridotto) { restanti.forEach(function (p) { p.classList.add("svanita"); }); return; }
    timer = setInterval(function () {
      var p = restanti.pop();
      if (!p) return ferma();
      p.classList.add("svanita");
    }, 140);
  });
})();
