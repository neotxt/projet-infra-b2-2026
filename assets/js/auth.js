/* YMMO - Authentification et utilitaires */

const Auth = {
  getToken()   { return localStorage.getItem("ymmo_token"); },
  getUser()    { try { return JSON.parse(localStorage.getItem("ymmo_user") || "null"); } catch { return null; } },
  isLoggedIn() { return !!this.getToken(); },
  getRole()    { return this.getUser()?.role || null; },
  isAgent()    { return ["super_admin", "admin_agence", "agent"].includes(this.getRole()); },
  isAdmin()    { return ["super_admin", "admin_agence"].includes(this.getRole()); },

  save(token, user) {
    localStorage.setItem("ymmo_token", token);
    localStorage.setItem("ymmo_user", JSON.stringify(user));
  },

  logout() {
    localStorage.removeItem("ymmo_token");
    localStorage.removeItem("ymmo_user");
  },

  redirectByRole() {
    const role = this.getRole();
    if (role === "super_admin" || role === "admin_agence") window.location.href = "/dashboard-admin.html";
    else if (role === "agent") window.location.href = "/dashboard-agent.html";
    else window.location.href = "/dashboard-client.html";
  },

  requireAuth() {
    if (!this.isLoggedIn()) {
      window.location.href = "/connexion.html?redirect=" + encodeURIComponent(window.location.pathname);
      return false;
    }
    return true;
  }
};

/* Toast notifications */
const Toast = {
  container: null,
  init() {
    if (!this.container) {
      this.container = document.createElement("div");
      this.container.className = "toast-container";
      document.body.appendChild(this.container);
    }
  },
  show(message, type = "info", duration = 4000) {
    this.init();
    const icons = { info: "ℹ️", success: "✅", error: "❌", warning: "⚠️" };
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    toast.innerHTML = `<span class="toast-icon">${icons[type]}</span><span class="toast-msg">${message}</span><span class="toast-close" onclick="this.parentElement.remove()">✕</span>`;
    this.container.appendChild(toast);
    setTimeout(() => { toast.style.animation = "fadeOut .3s ease forwards"; setTimeout(() => toast.remove(), 300); }, duration);
  }
};

/* Formatage */
const Fmt = {
  prix(v) {
    if (!v && v !== 0) return "—";
    if (v >= 1_000_000) return (v / 1_000_000).toFixed(2).replace(".", ",") + " M€";
    return Math.round(v).toLocaleString("fr-FR") + " €";
  },
  type(t) {
    const m = { appartement:"Appartement", maison:"Maison", villa:"Villa", studio:"Studio",
                bureau:"Bureau", local_commercial:"Local commercial", terrain:"Terrain", immeuble:"Immeuble" };
    return m[t] || t;
  },
  statut(s) {
    const m = { disponible:"Disponible", offre_en_cours:"Offre en cours", vendu:"Vendu" };
    return m[s] || s;
  },
  date(d) { return d ? new Date(d).toLocaleDateString("fr-FR") : "—"; },
  roleFr(r) {
    const m = { super_admin:"Super Admin", admin_agence:"Admin Agence", agent:"Agent", client:"Client" };
    return m[r] || r;
  }
};

/* Carte bien */
function buildCardBien(b) {
  const img = b.images?.[0]?.url || "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=600";
  return `
    <div class="card-bien">
      <div class="card-img">
        <img src="${img}" alt="${b.titre}" loading="lazy" onerror="this.src='https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=600'">
        <span class="card-badge">${b.type_transaction === "location" ? "Location" : "Vente"}</span>
      </div>
      <div class="card-body">
        <div class="card-type">${Fmt.type(b.type_bien)}</div>
        <div class="card-titre">${b.titre}</div>
        <div class="card-ville">📍 ${b.ville} (${b.code_postal})</div>
        <div class="card-specs">
          ${b.surface   ? `<div class="spec">📐 <strong>${b.surface}</strong> m²</div>` : ""}
          ${b.nb_pieces ? `<div class="spec">🚪 <strong>${b.nb_pieces}</strong> pièces</div>` : ""}
          ${b.nb_chambres ? `<div class="spec">🛏 <strong>${b.nb_chambres}</strong> ch.</div>` : ""}
        </div>
        <div class="card-footer">
          <div class="card-prix">${Fmt.prix(b.prix)}</div>
          <a href="/bien.html?id=${b.id}" class="btn-voir">Voir le bien</a>
        </div>
      </div>
    </div>`;
}

/* Header dynamique */
function updateHeaderAuth() {
  const user = Auth.getUser();
  const el = document.getElementById("header-auth");
  if (!el) return;
  if (user) {
    const href = Auth.isAdmin() ? "/dashboard-admin.html" : Auth.isAgent() ? "/dashboard-agent.html" : "/dashboard-client.html";
    el.innerHTML = `<a href="${href}" class="btn-espace">👤 ${user.prenom}</a>`;
  } else {
    el.innerHTML = `<a href="/connexion.html" class="btn-connexion">Connexion</a><a href="/inscription.html" class="btn-espace">S'inscrire</a>`;
  }
}

function initHamburger() {
  const btn = document.querySelector(".hamburger");
  const nav = document.querySelector(".nav");
  if (btn && nav) btn.addEventListener("click", () => nav.classList.toggle("open"));
}

document.addEventListener("DOMContentLoaded", () => {
  updateHeaderAuth();
  initHamburger();
});
