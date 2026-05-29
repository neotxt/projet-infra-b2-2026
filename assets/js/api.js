/* YMMO - Client API REST */

const API_BASE = "http://localhost:5000/api";

const Api = {
  async request(method, path, body = null, auth = true) {
    const headers = { "Content-Type": "application/json" };
    if (auth) {
      const token = localStorage.getItem("ymmo_token");
      if (token) headers["Authorization"] = `Bearer ${token}`;
    }
    const opts = { method, headers };
    if (body) opts.body = JSON.stringify(body);
    const res = await fetch(API_BASE + path, opts);
    if (res.status === 401) { Auth.logout(); window.location.href = "/connexion.html"; return; }
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw { status: res.status, message: data.erreur || "Erreur inconnue" };
    return data;
  },

  get:    (path, auth)       => Api.request("GET",    path, null, auth),
  post:   (path, body, auth) => Api.request("POST",   path, body, auth),
  put:    (path, body)       => Api.request("PUT",    path, body),
  delete: (path)             => Api.request("DELETE", path),

  /* Biens */
  getBiens:     (params = {}) => Api.get("/biens/?" + new URLSearchParams(params), false),
  getBien:      (id)          => Api.get(`/biens/${id}`, false),
  creerBien:    (data)        => Api.post("/biens/", data),
  supprimerBien:(id)          => Api.delete(`/biens/${id}`),

  /* Demandes */
  creerDemande: (id, data) => Api.post(`/biens/${id}/demandes`, data, false),
  mesDemandes:  ()         => Api.get("/biens/demandes/mes"),

  /* Agences */
  getAgences: () => Api.get("/agences/", false),

  /* Auth */
  connexion:   (data) => Api.post("/auth/connexion",  data, false),
  inscription: (data) => Api.post("/auth/inscription", data, false),
  me:          ()     => Api.get("/auth/me"),
  profil:      (data) => Api.put("/auth/profil", data),

  /* Analytics */
  resume:           ()      => Api.get("/analytique/resume"),
  ventesMensuelles: (annee) => Api.get(`/analytique/ventes-par-mois?annee=${annee}`),
  parType:          ()      => Api.get("/analytique/par-type"),
  parVille:         ()      => Api.get("/analytique/par-ville"),
  prixM2:           ()      => Api.get("/analytique/prix-m2"),
  tendancePrix:     ()      => Api.get("/analytique/tendance-prix"),
  biensPopulaires:  ()      => Api.get("/analytique/biens-populaires"),
  dashboardAgent:   ()      => Api.get("/analytique/dashboard-agent"),

  /* Admin */
  adminUtilisateurs: (p)       => Api.get("/admin/utilisateurs?" + new URLSearchParams(p)),
  adminCreerUser:    (data)    => Api.post("/admin/utilisateurs", data),
  adminModifUser:    (id, d)   => Api.put(`/admin/utilisateurs/${id}`, d),
  adminTousBiens:    ()        => Api.get("/admin/biens"),
  adminDemandes:     ()        => Api.get("/admin/demandes"),
  adminMajDemande:   (id, d)   => Api.put(`/admin/demandes/${id}`, d),
};
