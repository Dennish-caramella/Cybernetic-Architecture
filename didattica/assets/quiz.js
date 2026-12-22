// Quiz: <fieldset class="quiz" data-giusta="1"> con pulsanti; data-spiega = spiegazione mostrata dopo la risposta.
document.querySelectorAll(".quiz").forEach(q => {
  const b = [...q.querySelectorAll("button")], e = q.querySelector(".esito");
  b.forEach((x, i) => x.addEventListener("click", () => {
    const ok = i === +q.dataset.giusta;
    b.forEach(y => y.setAttribute("aria-pressed", y === x));
    e.className = "esito " + (ok ? "si" : "non");
    e.innerHTML = `<b>${ok ? "Giusto." : "Non è questa: riprova."}</b> `;
    if (ok) e.append(q.dataset.spiega);
  }));
});
