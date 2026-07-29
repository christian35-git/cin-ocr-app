import { api, ApiError } from "./apiClient.js";

describe("apiClient", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("lève une ApiError avec le détail renvoyé par le serveur en cas d'échec", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 409,
      headers: new Headers({ "content-type": "application/json" }),
      json: async () => ({ detail: "Doublon détecté" }),
    });

    await expect(api.checkDuplicate("101052018285")).rejects.toThrow("Doublon détecté");
  });

  it("checkDuplicate lève une ApiError avec le bon statut", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 500,
      headers: new Headers({ "content-type": "application/json" }),
      json: async () => ({ detail: "Erreur serveur" }),
    });

    try {
      await api.checkDuplicate("101052018285");
      throw new Error("aurait dû lever une exception");
    } catch (e) {
      expect(e).toBeInstanceOf(ApiError);
      expect(e.status).toBe(500);
      expect(e.message).toBe("Erreur serveur");
    }
  });

  it("listPeople retourne les données JSON en cas de succès", async () => {
    const donnees = [{ id: "1", nom: "Rakoto" }];
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      headers: new Headers({ "content-type": "application/json" }),
      json: async () => donnees,
    });

    const resultat = await api.listPeople();
    expect(resultat).toEqual(donnees);
  });

  it("downloadExport récupère le blob via une requête authentifiée", async () => {
    const contenuFictif = new Blob(["contenu-pdf"], { type: "application/pdf" });
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      headers: new Headers({ "content-type": "application/pdf" }),
      blob: async () => contenuFictif,
    });
    global.URL.createObjectURL = vi.fn(() => "blob:fake-url");
    global.URL.revokeObjectURL = vi.fn();

    await api.downloadExport("pdf");

    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining("/documents/export/pdf"),
      expect.any(Object)
    );
  });

  it("extractDocument rapporte la progression et résout avec les données extraites", async () => {
    const resultatAttendu = { cin_number: "101052018285", confidence: 0.9 };

    class FakeXHR {
      constructor() {
        this.upload = {};
        this.status = 200;
        this.responseText = JSON.stringify(resultatAttendu);
      }
      open() {}
      send() {
        this.upload.onprogress?.({ lengthComputable: true, loaded: 50, total: 100 });
        this.upload.onprogress?.({ lengthComputable: true, loaded: 100, total: 100 });
        this.onload?.();
      }
    }
    vi.stubGlobal("XMLHttpRequest", FakeXHR);

    const progressions = [];
    const resultat = await api.extractDocument(
      new File(["x"], "cin.png", { type: "image/png" }),
      (p) => progressions.push(p)
    );

    expect(progressions).toEqual([50, 100]);
    expect(resultat).toEqual(resultatAttendu);
  });

  it("extractDocument rejette avec une ApiError si le serveur renvoie une erreur", async () => {
    class FakeXHR {
      constructor() {
        this.upload = {};
        this.status = 422;
        this.responseText = JSON.stringify({ detail: "Image illisible" });
      }
      open() {}
      send() {
        this.onload?.();
      }
    }
    vi.stubGlobal("XMLHttpRequest", FakeXHR);

    await expect(
      api.extractDocument(new File(["x"], "cin.png", { type: "image/png" }))
    ).rejects.toMatchObject({ status: 422, message: "Image illisible" });
  });
});
