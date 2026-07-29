const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";
const CLE_TOKEN = "cin_app_token";

class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

let gestionnaireNonAutorise = null;

function getToken() {
  return localStorage.getItem(CLE_TOKEN);
}

function setToken(token) {
  localStorage.setItem(CLE_TOKEN, token);
}

function clearToken() {
  localStorage.removeItem(CLE_TOKEN);
}

/** Appelé automatiquement dès qu'une requête authentifiée reçoit un 401
 * (token absent, invalide ou expiré) — permet à AuthContext de
 * déconnecter l'utilisateur et de le rediriger vers /login. */
function onUnauthorized(callback) {
  gestionnaireNonAutorise = callback;
}

async function request(path, options = {}) {
  const token = getToken();
  const headers = {
    ...(options.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };

  const response = await fetch(`${API_URL}${path}`, { ...options, headers });

  if (response.status === 401 && path !== "/auth/login") {
    clearToken();
    gestionnaireNonAutorise?.();
  }

  if (!response.ok) {
    let detail = `Erreur ${response.status}`;
    try {
      const data = await response.json();
      detail = data.detail || detail;
    } catch {
      /* réponse non-JSON, on garde le message par défaut */
    }
    throw new ApiError(detail, response.status);
  }

  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    return response.json();
  }
  return response.blob();
}

export const api = {
  // Authentification
  async login(username, password) {
    const donnees = await request("/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    });
    setToken(donnees.access_token);
    return donnees;
  },
  logout() {
    clearToken();
  },
  isAuthenticated() {
    return Boolean(getToken());
  },
  onUnauthorized,

  // Documents
  extractDocument(file, onProgress) {
    const form = new FormData();
    form.append("file", file);

    // fetch() ne donne pas la progression d'UPLOAD (seulement de
    // téléchargement de la réponse) — XMLHttpRequest est nécessaire ici
    // pour afficher une vraie barre de progression sur de grosses images.
    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      xhr.open("POST", `${API_URL}/documents/extract`);
      const token = getToken();
      if (token) xhr.setRequestHeader("Authorization", `Bearer ${token}`);

      xhr.upload.onprogress = (event) => {
        if (event.lengthComputable && onProgress) {
          onProgress(Math.round((event.loaded / event.total) * 100));
        }
      };

      xhr.onload = () => {
        let data;
        try {
          data = JSON.parse(xhr.responseText);
        } catch {
          data = null;
        }
        if (xhr.status >= 200 && xhr.status < 300) {
          resolve(data);
        } else {
          if (xhr.status === 401) {
            clearToken();
            gestionnaireNonAutorise?.();
          }
          reject(new ApiError(data?.detail || `Erreur ${xhr.status}`, xhr.status));
        }
      };

      xhr.onerror = () => reject(new ApiError("Erreur réseau pendant l'envoi", 0));

      xhr.send(form);
    });
  },
  async downloadExport(format) {
    // window.open(url) ne peut pas transmettre l'en-tête Authorization :
    // maintenant que cette route est protégée par JWT, on récupère le
    // fichier via une requête authentifiée puis on déclenche le
    // téléchargement nous-mêmes via une URL de blob temporaire.
    const blob = await request(`/documents/export/${format}`);
    const extensions = { pdf: "pdf", excel: "xlsx", json: "json" };
    const url = URL.createObjectURL(blob);
    const lien = document.createElement("a");
    lien.href = url;
    lien.download = `export.${extensions[format] || format}`;
    document.body.appendChild(lien);
    lien.click();
    lien.remove();
    URL.revokeObjectURL(url);
  },

  // Personnes
  createPerson(dto) {
    return request("/people", { method: "POST", body: JSON.stringify(dto) });
  },
  listPeople({ limit = 100, offset = 0 } = {}) {
    return request(`/people?limit=${limit}&offset=${offset}`);
  },
  getPerson(id) {
    return request(`/people/${id}`);
  },
  updatePerson(id, dto) {
    return request(`/people/${id}`, { method: "PUT", body: JSON.stringify(dto) });
  },
  deletePerson(id) {
    return request(`/people/${id}`, { method: "DELETE" });
  },
  checkDuplicate(cinNumber) {
    return request(`/people/check-duplicate/${encodeURIComponent(cinNumber)}`);
  },

  // Statistiques
  getStatistics() {
    return request("/statistics");
  },
};

export { ApiError };
