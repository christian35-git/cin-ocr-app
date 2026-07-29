import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { AuthProvider, useAuth } from "./AuthContext.jsx";
import { api } from "../services/apiClient.js";

vi.mock("../services/apiClient.js", () => ({
  api: {
    isAuthenticated: vi.fn(() => false),
    onUnauthorized: vi.fn(),
    login: vi.fn(),
    logout: vi.fn(),
  },
}));

function ConsommateurDeTest() {
  const { estAuthentifie, connecter, deconnecter } = useAuth();
  return (
    <div>
      <span data-testid="etat">{estAuthentifie ? "connecte" : "deconnecte"}</span>
      <button onClick={() => connecter("admin", "admin123")}>Connexion</button>
      <button onClick={deconnecter}>Déconnexion</button>
    </div>
  );
}

describe("AuthContext", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    api.isAuthenticated.mockReturnValue(false);
  });

  it("démarre déconnecté si aucun token n'est stocké", () => {
    render(
      <AuthProvider>
        <ConsommateurDeTest />
      </AuthProvider>
    );
    expect(screen.getByTestId("etat")).toHaveTextContent("deconnecte");
  });

  it("passe à l'état connecté après un login réussi", async () => {
    api.login.mockResolvedValue({ access_token: "faux-token" });
    const utilisateur = userEvent.setup();

    render(
      <AuthProvider>
        <ConsommateurDeTest />
      </AuthProvider>
    );

    await utilisateur.click(screen.getByRole("button", { name: "Connexion" }));

    await waitFor(() => expect(screen.getByTestId("etat")).toHaveTextContent("connecte"));
    expect(api.login).toHaveBeenCalledWith("admin", "admin123");
  });

  it("repasse à l'état déconnecté après déconnexion", async () => {
    api.login.mockResolvedValue({ access_token: "faux-token" });
    const utilisateur = userEvent.setup();

    render(
      <AuthProvider>
        <ConsommateurDeTest />
      </AuthProvider>
    );

    await utilisateur.click(screen.getByRole("button", { name: "Connexion" }));
    await waitFor(() => expect(screen.getByTestId("etat")).toHaveTextContent("connecte"));

    await utilisateur.click(screen.getByRole("button", { name: "Déconnexion" }));
    expect(screen.getByTestId("etat")).toHaveTextContent("deconnecte");
    expect(api.logout).toHaveBeenCalled();
  });

  it("s'enregistre auprès de l'API pour être notifié des 401", () => {
    render(
      <AuthProvider>
        <ConsommateurDeTest />
      </AuthProvider>
    );
    expect(api.onUnauthorized).toHaveBeenCalledWith(expect.any(Function));
  });
});
