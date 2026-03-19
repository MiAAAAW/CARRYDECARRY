import { Outlet, Link, useLocation } from "react-router-dom";

export function Layout() {
  const location = useLocation();

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-6 py-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-6">
            <Link to="/" className="text-lg font-bold text-gray-900">
              OCR Project
            </Link>
            <nav className="flex gap-4">
              <Link
                to="/caras"
                className={`text-sm ${
                  location.pathname === "/caras"
                    ? "text-gray-900 font-medium"
                    : "text-gray-500 hover:text-gray-700"
                }`}
              >
                Caras
              </Link>
            </nav>
          </div>
          <span className="text-xs text-gray-400">Demo v0.1</span>
        </div>
      </header>
      <main>
        <Outlet />
      </main>
    </div>
  );
}
