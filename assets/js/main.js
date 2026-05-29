/* YMMO - Page d'accueil */

document.addEventListener("DOMContentLoaded", async () => {
  await Promise.all([chargerBiens(), chargerStats()]);
  initSearch();
});

function initSearch() {
  document.getElementById("hero-search-form")?.addEventListener("submit", e => {
    e.preventDefault();
    const params = new URLSearchParams();
    const ville  = document.getElementById("search-ville")?.value;
    const type   = document.getElementById("search-type")?.value;
    const budget = document.getElementById("search-budget")?.value;
    if (ville)  params.set("ville", ville);
    if (type)   params.set("type_bien", type);
    if (budget) params.set("prix_max", budget);
    window.location.href = "/acheter.html?" + params.toString();
  });
}

async function chargerBiens() {
  const grid = document.getElementById("vedette-grid");
  if (!grid) return;
  grid.innerHTML = `<div class="loader"><div class="spinner"></div></div>`;
  try {
    const { biens } = await Api.getBiens({ par_page: 3 });
    grid.innerHTML = (biens || []).map(b => buildCardBien(b)).join("");
  } catch {
    grid.innerHTML = `<p style="text-align:center;color:var(--text-muted)">Impossible de charger les biens.</p>`;
  }
}

async function chargerStats() {
  const el = document.getElementById("stat-biens");
  if (!el) return;
  try {
    const { total } = await Api.getBiens({ par_page: 1 });
    el.textContent = total || 0;
  } catch { }
}
