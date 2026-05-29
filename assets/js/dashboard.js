/* YMMO - Dashboard */

document.addEventListener("DOMContentLoaded", () => {
  if (!Auth.requireAuth()) return;
  initSidebar();
  initTopbar();
  const page = document.body.dataset.page;
  if (page === "client") initClient();
  if (page === "agent")  initAgent();
  if (page === "admin")  initAdmin();
});

function initSidebar() {
  const user = Auth.getUser();
  if (!user) return;
  const nameEl = document.getElementById("sidebar-user-name");
  const roleEl = document.getElementById("sidebar-user-role");
  const avEl   = document.getElementById("sidebar-avatar");
  if (nameEl) nameEl.textContent = `${user.prenom} ${user.nom}`;
  if (roleEl) roleEl.textContent = Fmt.roleFr(user.role);
  if (avEl)   avEl.textContent   = user.prenom[0].toUpperCase();

  document.getElementById("sidebar-toggle")?.addEventListener("click", () => {
    document.querySelector(".sidebar")?.classList.toggle("open");
  });
}

function initTopbar() {
  const user = Auth.getUser();
  const title = document.getElementById("topbar-title");
  if (title && user) title.textContent = `Bonjour, ${user.prenom} 👋`;
  document.getElementById("btn-logout")?.addEventListener("click", () => {
    Auth.logout();
    window.location.href = "/index.html";
  });
}

/* ── CLIENT ── */
async function initClient() {
  await chargerDemandesClient();
  initProfilForm();
}

async function chargerDemandesClient() {
  const tbl = document.getElementById("client-demandes-body");
  if (!tbl) return;
  try {
    const demandes = await Api.mesDemandes();
    if (!demandes.length) {
      tbl.innerHTML = `<tr><td colspan="4" style="text-align:center;color:var(--text-muted)">Aucune demande</td></tr>`;
    } else {
      tbl.innerHTML = demandes.map(d => `
        <tr>
          <td><a href="/bien.html?id=${d.bien_id}" style="color:var(--primary);font-weight:600">${d.bien_titre || "—"}</a></td>
          <td>${d.bien_ville || "—"}</td>
          <td>${Fmt.date(d.created_at)}</td>
          <td>${badgeStatut(d.statut)}</td>
        </tr>`).join("");
    }
  } catch { tbl.innerHTML = `<tr><td colspan="4" style="color:var(--error)">Erreur</td></tr>`; }
}

function initProfilForm() {
  const form = document.getElementById("profil-form");
  if (!form) return;
  const user = Auth.getUser();
  if (user) {
    ["prenom", "nom", "telephone"].forEach(k => {
      const el = document.getElementById(`p-${k}`);
      if (el) el.value = user[k] || "";
    });
    const emailEl = document.getElementById("p-email");
    if (emailEl) { emailEl.value = user.email; emailEl.disabled = true; }
  }
  form.addEventListener("submit", async e => {
    e.preventDefault();
    const btn = form.querySelector("button[type=submit]");
    btn.disabled = true;
    try {
      await Api.profil({
        prenom: document.getElementById("p-prenom").value,
        nom:    document.getElementById("p-nom").value,
        telephone: document.getElementById("p-telephone").value
      });
      const updated = { ...Auth.getUser(),
        prenom: document.getElementById("p-prenom").value,
        nom:    document.getElementById("p-nom").value
      };
      localStorage.setItem("ymmo_user", JSON.stringify(updated));
      Toast.show("Profil mis à jour ✅", "success");
    } catch (err) {
      Toast.show(err.message || "Erreur", "error");
    } finally { btn.disabled = false; }
  });
}

/* ── AGENT ── */
async function initAgent() {
  try {
    const data = await Api.dashboardAgent();
    const set = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
    set("kpi-biens",    data.mes_biens);
    set("kpi-vendus",   data.biens_vendus);
    set("kpi-demandes", data.nouvelles_demandes);

    const biensList = document.getElementById("agent-biens-list");
    if (biensList) {
      biensList.innerHTML = data.derniers_biens.length
        ? data.derniers_biens.map(b => `
          <div class="prop-item">
            ${b.image ? `<img class="prop-thumb" src="${b.image}" alt="">` : `<div class="prop-thumb-placeholder">🏠</div>`}
            <div class="prop-info">
              <div class="prop-name">${b.titre}</div>
              <div class="prop-meta">${b.ville} · ${Fmt.type(b.type_bien)}</div>
            </div>
            <div>
              <div class="prop-price">${Fmt.prix(b.prix)}</div>
              ${badgeStatut(b.statut)}
            </div>
          </div>`).join("")
        : `<p style="color:var(--text-muted)">Aucun bien publié.</p>`;
    }

    const demList = document.getElementById("agent-demandes-list");
    if (demList) {
      demList.innerHTML = data.dernieres_demandes.length
        ? data.dernieres_demandes.map(d => `
          <div class="inq-item">
            <div class="inq-header">
              <span class="inq-contact">${d.nom_contact || "Anonyme"}</span>
              <span class="inq-date">${Fmt.date(d.created_at)}</span>
            </div>
            <div class="inq-bien">Pour : ${d.bien_titre || "—"}</div>
            <div class="inq-msg">${d.message}</div>
          </div>`).join("")
        : `<p style="color:var(--text-muted)">Aucune demande.</p>`;
    }
  } catch (err) { Toast.show("Erreur : " + (err.message || ""), "error"); }

  await chargerMesBiens();
  await chargerMesDemandes();
  initFormNouveauBien();
}

async function chargerMesBiens() {
  const tbl = document.getElementById("mes-biens-body");
  if (!tbl) return;
  try {
    const biens = await Api.adminTousBiens();
    const userId = Auth.getUser()?.id;
    const mesBiens = biens.filter(b => b.agent_id === userId);
    tbl.innerHTML = mesBiens.length
      ? mesBiens.map(b => `
        <tr>
          <td style="font-weight:600;color:var(--primary)">${b.titre}</td>
          <td>${b.ville}</td>
          <td>${Fmt.type(b.type_bien)}</td>
          <td>${Fmt.prix(b.prix)}</td>
          <td>${b.vues || 0}</td>
          <td>${badgeStatut(b.statut)}</td>
          <td><a href="/bien.html?id=${b.id}" class="btn btn-sm btn-outline">Voir</a></td>
        </tr>`).join("")
      : `<tr><td colspan="7" style="text-align:center;color:var(--text-muted)">Aucun bien</td></tr>`;
  } catch { tbl.innerHTML = `<tr><td colspan="7" style="color:var(--error)">Erreur</td></tr>`; }
}

async function chargerMesDemandes() {
  const tbl = document.getElementById("mes-demandes-body");
  if (!tbl) return;
  try {
    const demandes = await Api.mesDemandes();
    tbl.innerHTML = demandes.length
      ? demandes.map(d => `
        <tr>
          <td>${d.nom_contact || "—"}</td>
          <td style="font-size:.82rem">${d.email_contact || "—"}</td>
          <td><a href="/bien.html?id=${d.bien_id}" style="color:var(--primary)">${d.bien_titre || "—"}</a></td>
          <td>${Fmt.date(d.created_at)}</td>
          <td>${badgeStatut(d.statut)}</td>
          <td>
            <select onchange="majDemande(${d.id},this.value)" class="form-control" style="padding:4px 8px;font-size:.8rem">
              ${["nouvelle","en_cours","traitee","fermee"].map(s => `<option value="${s}" ${d.statut===s?"selected":""}>${s}</option>`).join("")}
            </select>
          </td>
        </tr>`).join("")
      : `<tr><td colspan="6" style="text-align:center;color:var(--text-muted)">Aucune demande</td></tr>`;
  } catch { tbl.innerHTML = `<tr><td colspan="6" style="color:var(--error)">Erreur</td></tr>`; }
}

window.majDemande = async (id, statut) => {
  try { await Api.adminMajDemande(id, { statut }); Toast.show("Statut mis à jour", "success"); }
  catch { Toast.show("Erreur", "error"); }
};

function initFormNouveauBien() {
  const form = document.getElementById("form-nouveau-bien");
  if (!form) return;
  form.addEventListener("submit", async e => {
    e.preventDefault();
    const btn = form.querySelector("button[type=submit]");
    btn.disabled = true; btn.textContent = "Publication…";
    const data = Object.fromEntries(new FormData(form));
    try {
      await Api.creerBien(data);
      Toast.show("Bien publié !", "success");
      form.reset();
      chargerMesBiens();
    } catch (err) { Toast.show(err.message || "Erreur", "error"); }
    finally { btn.disabled = false; btn.textContent = "Publier le bien"; }
  });
}

/* ── ADMIN ── */
async function initAdmin() {
  await chargerResumeAdmin();
  await chargerTousBiens();
  await chargerTousUtilisateurs();
  await chargerToutesDemandes();
  initFormCreerUser();
}

async function chargerResumeAdmin() {
  try {
    const r = await Api.resume();
    const set = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
    set("kpi-dispo",    r.biens_disponibles);
    set("kpi-vendus-a", r.biens_vendus);
    set("kpi-clients",  r.nb_clients);
    set("kpi-dem",      r.nouvelles_demandes);
    set("kpi-ca",       Fmt.prix(r.chiffre_affaires_annee));
  } catch { }
}

async function chargerTousBiens() {
  const tbl = document.getElementById("admin-biens-body");
  if (!tbl) return;
  try {
    const biens = await Api.adminTousBiens();
    tbl.innerHTML = biens.map(b => `
      <tr>
        <td style="font-weight:600"><a href="/bien.html?id=${b.id}" style="color:var(--primary)">${b.titre}</a></td>
        <td>${b.ville}</td>
        <td>${Fmt.type(b.type_bien)}</td>
        <td>${Fmt.prix(b.prix)}</td>
        <td>${b.agent_nom || "—"}</td>
        <td>${badgeStatut(b.statut)}</td>
        <td><button class="btn btn-sm btn-outline" style="color:var(--error);border-color:var(--error)"
            onclick="supprimerBien(${b.id},'${b.titre.replace(/'/g,"\\'")}')">Supprimer</button></td>
      </tr>`).join("");
  } catch { tbl.innerHTML = `<tr><td colspan="7" style="color:var(--error)">Erreur</td></tr>`; }
}

window.supprimerBien = async (id, titre) => {
  if (!confirm(`Supprimer "${titre}" ?`)) return;
  try { await Api.supprimerBien(id); Toast.show("Supprimé", "success"); chargerTousBiens(); }
  catch (err) { Toast.show(err.message || "Erreur", "error"); }
};

async function chargerTousUtilisateurs() {
  const tbl = document.getElementById("admin-users-body");
  if (!tbl) return;
  try {
    const users = await Api.adminUtilisateurs({});
    tbl.innerHTML = users.map(u => `
      <tr>
        <td style="font-weight:600">${u.prenom} ${u.nom}</td>
        <td style="font-size:.82rem">${u.email}</td>
        <td>${badgeRole(u.role)}</td>
        <td>${u.agence_nom || "—"}</td>
        <td>${Fmt.date(u.created_at)}</td>
        <td>
          <select onchange="majRole(${u.id},this.value)" class="form-control" style="padding:4px 8px;font-size:.8rem">
            ${["client","agent","admin_agence","super_admin"].map(r =>
              `<option value="${r}" ${u.role===r?"selected":""}>${Fmt.roleFr(r)}</option>`).join("")}
          </select>
        </td>
      </tr>`).join("");
  } catch { tbl.innerHTML = `<tr><td colspan="6" style="color:var(--error)">Erreur</td></tr>`; }
}

window.majRole = async (id, role) => {
  try { await Api.adminModifUser(id, { role }); Toast.show("Rôle mis à jour", "success"); }
  catch { Toast.show("Erreur", "error"); }
};

async function chargerToutesDemandes() {
  const tbl = document.getElementById("admin-demandes-body");
  if (!tbl) return;
  try {
    const demandes = await Api.adminDemandes();
    tbl.innerHTML = demandes.map(d => `
      <tr>
        <td>${d.nom_contact || "—"}</td>
        <td style="font-size:.82rem">${d.email_contact || "—"}</td>
        <td><a href="/bien.html?id=${d.bien_id}" style="color:var(--primary)">${d.bien_titre || "—"}</a></td>
        <td>${d.agent_nom || "—"}</td>
        <td>${Fmt.date(d.created_at)}</td>
        <td>${badgeStatut(d.statut)}</td>
      </tr>`).join("");
  } catch { tbl.innerHTML = `<tr><td colspan="6" style="color:var(--error)">Erreur</td></tr>`; }
}

function initFormCreerUser() {
  const form = document.getElementById("form-creer-user");
  if (!form) return;
  form.addEventListener("submit", async e => {
    e.preventDefault();
    const btn = form.querySelector("button[type=submit]");
    btn.disabled = true;
    try {
      await Api.adminCreerUser(Object.fromEntries(new FormData(form)));
      Toast.show("Utilisateur créé !", "success");
      form.reset();
      chargerTousUtilisateurs();
    } catch (err) { Toast.show(err.message || "Erreur", "error"); }
    finally { btn.disabled = false; }
  });
}

/* Badges */
function badgeStatut(s) {
  const cls = { disponible:"badge-green", offre_en_cours:"badge-yellow", vendu:"badge-gray",
                nouvelle:"badge-blue", en_cours:"badge-yellow", traitee:"badge-green", fermee:"badge-gray" };
  const lbl = { disponible:"Disponible", offre_en_cours:"Offre", vendu:"Vendu",
                nouvelle:"Nouvelle", en_cours:"En cours", traitee:"Traitée", fermee:"Fermée" };
  return `<span class="badge ${cls[s]||"badge-gray"}">${lbl[s]||s}</span>`;
}

function badgeRole(r) {
  const cls = { super_admin:"badge-red", admin_agence:"badge-blue", agent:"badge-yellow", client:"badge-green" };
  return `<span class="badge ${cls[r]||"badge-gray"}">${Fmt.roleFr(r)}</span>`;
}
