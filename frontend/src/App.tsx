import { Routes, Route, Navigate } from "react-router-dom";
import { Layout } from "./components/layout";
import { CarasList } from "./pages/caras-list";
import { DigitalTwin } from "./pages/digital-twin";

export function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Navigate to="/caras" replace />} />
        <Route path="/caras" element={<CarasList />} />
        <Route path="/caras/:caraId" element={<DigitalTwin />} />
      </Route>
    </Routes>
  );
}
