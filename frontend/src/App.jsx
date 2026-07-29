import { Routes, Route } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext.jsx";
import RequireAuth from "./components/layout/RequireAuth.jsx";
import AppLayout from "./components/layout/AppLayout.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import HomePage from "./pages/HomePage.jsx";
import VerifyPage from "./pages/VerifyPage.jsx";
import PeoplePage from "./pages/PeoplePage.jsx";
import StatsPage from "./pages/StatsPage.jsx";

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route
          element={
            <RequireAuth>
              <AppLayout />
            </RequireAuth>
          }
        >
          <Route path="/" element={<HomePage />} />
          <Route path="/verify" element={<VerifyPage />} />
          <Route path="/people" element={<PeoplePage />} />
          <Route path="/stats" element={<StatsPage />} />
        </Route>
      </Routes>
    </AuthProvider>
  );
}
