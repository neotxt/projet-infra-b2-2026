/* YMMO - Listing et détail des biens */

/* ---- Page acheter.html ---- */
if (document.getElementById("biens-grid")) {
  let state = { page: 1, parPage: 12, total: 0, pages: 0, filters: {} };

  document.addEventListener("DOMContentLoaded", () => {
    readUrlParams();
    chargerBiens();
    initFilters();
  });

  function readUrlParams() {
    const p = new URLSearchParams(window.location.search);
    const champs = ["ville", "type_bien", "prix_min", "prix_max", "surface_min", "nb_pieces"];
    champs.forEach(k => {
      if (p.has(k)) {
        state.filters[k] = p.get(k);
        const el = document.getElementById("f-" + k.replace(/_/g, "-"));
        if (el) el.value = p.get(k);
      }
    });
  }

  function initFilters() {
    document.getElementById("btn-filtrer")?.addEventListener("click", appliquerFiltres);
    document.getElementById("btn-reset")?.addEventListener("click", () => {
      state.filters = {}; state.page = 1;
      document.querySelectorAll(".filter-panel input").forEach(el => el.value = "");
      document.querySelectorAll(".chip").forEach(c => c.classList.remove("active"));
      document.querySelector(".chip")?.classList.add("active");
      chargerBiens();
    });
    document.querySelectorAll(".chip[data-type]").forEach(c => {
      c.addEventListener("click", () => {
        c.closest(".chip-group").querySelectorAll(".chip").forEach(x => x.classList.remove("active"));
        c.classList.add("active");
        state.filters.type_bien = c.dataset.type || "";
        state.page = 1;
        chargerBiens();
      });
    });
  }

  function appliquerFiltres() {
    state.filters = {};
    const get = id => document.getElementById(id)?.value?.trim() || "";
    const v = get("f-ville"); if (v) state.filters.ville = v;
    const t = document.querySelector(".chip[data-type].active")?.dataset.type; if (t) state.filters.type_bien = t;
    const pmin = get("f-prix-min"); if (pmin) state.filters.prix_min = pmin;
    const pmax = get("f-prix-max"); if (pmax) state.filters.prix_max = pmax;
    const smin = get("f-surface-min"); if (smin) state.filters.surface_min = smin;
    const pieces = get("f-pieces"); if (pieces) state.filters.nb_pieces = pieces;
    state.page = 1;
    chargerBiens();
  }

  async function chargerBiens() {
    const grid = document.getElementById("biens-grid");
    const countEl = document.getElementById("biens-count");
    grid.innerHTML = `<div class="loader" style="grid-column:1/-1"><div class="spinner"></div></div>`;
    try {
      const data = await Api.getBiens({ ...state.filters, statut: "disponible", page: state.page, par_page: state.parPage });
      state.total = data.total; state.pages = data.pages;
      if (countEl) countEl.textContent = `${data.total} bien${data.total > 1 ? "s" : ""} trouvé${data.total > 1 ? "s" : ""}`;
      if (!data.biens?.length) {
        grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1"><div class="icon">🏠</div><h3>Aucun bien trouvé</h3><p>Modifiez vos critères de recherche.</p></div>`;
      } else {
        grid.innerHTML = data.biens.map(b => buildCardBien(b)).join("");
      }
      renderPagination();
    } catch (err) {
      grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1"><div class="icon">⚠️</div><h3>Erreur</h3><p>${err.message}</p></div>`;
    }
  }

  function renderPagination() {
    const pag = document.getElementById("pagination");
    if (!pag || state.pages <= 1) { if (pag) pag.innerHTML = ""; return; }
    let html = `<button class="page-btn" onclick="goPage(${state.page-1})" ${state.page<=1?"disabled":""}>◀</button>`;
    for (let i = 1; i <= state.pages; i++) {
      if (i === 1 || i === state.pages || Math.abs(i - state.page) <= 1)
        html += `<button class="page-btn ${i===state.page?"active":""}" onclick="goPage(${i})">${i}</button>`;
      else if (Math.abs(i - state.page) === 2)
        html += `<span style="padding:0 4px;color:var(--text-muted)">…</span>`;
    }
    html += `<button class="page-btn" onclick="goPage(${state.page+1})" ${state.page>=state.pages?"disabled":""}>▶</button>`;
    pag.innerHTML = html;
  }

  window.goPage = p => { if (p >= 1 && p <= state.pages) { state.page = p; chargerBiens(); window.scrollTo({top:0,behavior:"smooth"}); } };
}

/* ---- Page bien.html ---- */
if (document.getElementById("bien-detail")) {
  document.addEventListener("DOMContentLoaded", chargerDetail);

  async function chargerDetail() {
    const id = new URLSearchParams(window.location.search).get("id");
    if (!id) { window.location.href = "/acheter.html"; return; }
    const container = document.getElementById("bien-detail");
    container.innerHTML = `<div class="loader"><div class="spinner"></div></div>`;
    try {
      const bien = await Api.getBien(id);
      renderDetail(bien);
    } catch {
      container.innerHTML = `<div class="empty-state"><div class="icon">⚠️</div><h3>Bien introuvable</h3></div>`;
    }
  }

  function feat(label, val) {
    const ok = val === 1 || val === "1" || val === true;
    return `<div class="feature-item ${ok?"":"inactive"}"><span class="icon">${ok?"✅":"❌"}</span>${label}</div>`;
  }

  function renderDetail(b) {
    document.title = `${b.titre} – Ymmo`;
    document.getElementById("breadcrumb-bien").textContent = b.titre;
    const imgs = b.images?.length ? b.images : [{url:"https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=800"}];

    document.getElementById("bien-detail").innerHTML = `
      <div class="bien-detail-grid container">
        <div>
          <div class="gallery">
            <div class="gallery-main">
              <img id="main-img" src="${imgs[0].url}" alt="${b.titre}" onerror="this.src='https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=800'">
            </div>
            ${imgs.length > 1 ? `<div class="gallery-thumbs">${imgs.map((img,i) => `<img class="gallery-thumb ${i===0?"active":""}" src="${img.url}" onclick="changeImg('${img.url}',this)">`).join("")}</div>` : ""}
          </div>

          <div class="bien-header">
            <span class="bien-type-badge">${Fmt.type(b.type_bien)}</span>
            <h1 class="bien-titre">${b.titre}</h1>
            <div class="bien-localisation">📍 ${b.adresse}, ${b.ville} ${b.code_postal}</div>
            <div class="bien-prix-header">${Fmt.prix(b.prix)}</div>
          </div>

          <div class="bien-specs-grid">
            ${b.surface        ? `<div class="spec-item"><div class="si-val">${b.surface} m²</div><div class="si-lbl">Surface</div></div>` : ""}
            ${b.nb_pieces      ? `<div class="spec-item"><div class="si-val">${b.nb_pieces}</div><div class="si-lbl">Pièces</div></div>` : ""}
            ${b.nb_chambres    ? `<div class="spec-item"><div class="si-val">${b.nb_chambres}</div><div class="si-lbl">Chambres</div></div>` : ""}
            ${b.nb_salles_bain ? `<div class="spec-item"><div class="si-val">${b.nb_salles_bain}</div><div class="si-lbl">Sdb</div></div>` : ""}
            ${b.annee_construction ? `<div class="spec-item"><div class="si-val">${b.annee_construction}</div><div class="si-lbl">Année</div></div>` : ""}
            ${b.dpe            ? `<div class="spec-item"><div class="si-val">${b.dpe}</div><div class="si-lbl">DPE</div></div>` : ""}
          </div>

          ${b.description ? `<div style="margin:24px 0"><h2 style="color:var(--primary);font-size:1.1rem;margin-bottom:10px">Description</h2><p style="line-height:1.8">${b.description}</p></div>` : ""}

          <div style="margin:24px 0">
            <h2 style="color:var(--primary);font-size:1.1rem;margin-bottom:12px">Équipements</h2>
            <div class="features-grid">
              ${feat("Parking",   b.parking)}
              ${feat("Jardin",    b.jardin)}
              ${feat("Balcon",    b.balcon)}
              ${feat("Cave",      b.cave)}
              ${feat("Ascenseur", b.ascenseur)}
            </div>
          </div>

          ${b.similaires?.length ? `
          <div style="margin-top:40px">
            <h2 style="color:var(--primary);font-size:1.1rem;margin-bottom:16px">Biens similaires</h2>
            <div class="cards-grid">${b.similaires.map(s => buildCardBien(s)).join("")}</div>
          </div>` : ""}
        </div>

        <!-- Contact -->
        <div class="contact-card">
          <div class="agent-info">
            <div class="agent-avatar">${(b.agent_nom||"Y")[0]}</div>
            <div>
              <div class="agent-name">${b.agent_nom || "Équipe Ymmo"}</div>
              <div class="agent-agency">${b.agence_nom || "Ymmo"}</div>
            </div>
          </div>
          <div class="bien-prix-header" style="font-size:1.4rem;margin-bottom:16px">${Fmt.prix(b.prix)}</div>
          <form onsubmit="envoyerDemande(event,${b.id})">
            <div class="form-group">
              <label>Nom complet <span class="required">*</span></label>
              <input type="text" class="form-control" id="c-nom" required placeholder="Jean Dupont">
            </div>
            <div class="form-group">
              <label>Email <span class="required">*</span></label>
              <input type="email" class="form-control" id="c-email" required placeholder="jean@exemple.fr">
            </div>
            <div class="form-group">
              <label>Téléphone</label>
              <input type="tel" class="form-control" id="c-tel" placeholder="06 00 00 00 00">
            </div>
            <div class="form-group">
              <label>Message <span class="required">*</span></label>
              <textarea class="form-control" id="c-msg" rows="3" required placeholder="Je souhaite visiter ce bien…"></textarea>
            </div>
            <button type="submit" class="btn btn-primary btn-full" id="btn-send">📩 Envoyer</button>
          </form>
          <p style="text-align:center;font-size:.75rem;color:var(--text-muted);margin-top:12px">Réf. YM-${String(b.id).padStart(5,"0")}</p>
        </div>
      </div>`;
  }

  window.changeImg = (src, thumb) => {
    document.getElementById("main-img").src = src;
    document.querySelectorAll(".gallery-thumb").forEach(t => t.classList.remove("active"));
    thumb.classList.add("active");
  };

  window.envoyerDemande = async (e, bienId) => {
    e.preventDefault();
    const btn = document.getElementById("btn-send");
    btn.disabled = true; btn.textContent = "Envoi…";
    try {
      await Api.creerDemande(bienId, {
        nom: document.getElementById("c-nom").value,
        email: document.getElementById("c-email").value,
        telephone: document.getElementById("c-tel").value,
        message: document.getElementById("c-msg").value
      });
      Toast.show("Demande envoyée ! Un agent vous contactera rapidement.", "success", 6000);
      e.target.reset();
    } catch (err) {
      Toast.show(err.message || "Erreur lors de l'envoi", "error");
    } finally {
      btn.disabled = false; btn.textContent = "📩 Envoyer";
    }
  };
}
