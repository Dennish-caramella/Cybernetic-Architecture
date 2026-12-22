// Barre orizzontali con più viste: barre(elemento, {max, viste:{nome:[[etichetta, valore, evidenziata], ...]}})
function barre(el, d) {
  const c = document.createElement("div"), g = document.createElement("div"); c.className = "comandi"; el.append(c, g);
  const mostra = n => {
    [...c.children].forEach(b => b.setAttribute("aria-pressed", b.textContent === n));
    g.replaceChildren(...d.viste[n].map(([t, v, ev]) => {
      const r = document.createElement("div"); r.className = "riga" + (ev ? " evid" : "");
      r.innerHTML = `<span></span><div><i style="width:${(v / d.max * 80).toFixed(1)}%"></i><b>${v.toLocaleString("it-IT", {minimumFractionDigits: 1})}</b></div>`;
      r.firstChild.textContent = t; return r;
    }));
  };
  Object.keys(d.viste).forEach(n => { const b = document.createElement("button"); b.type = "button"; b.textContent = n; b.onclick = () => mostra(n); c.append(b); });
  mostra(Object.keys(d.viste)[0]);
}
