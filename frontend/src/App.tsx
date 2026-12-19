import { Route, Routes } from "react-router";

import { AuthProvider } from "./auth/AuthContext";
import { RedirectIfSignedIn, RequireRole } from "./auth/guards";
import { ToastProvider } from "./components/Toast";
import { Layout } from "./components/Layout";
import { AdminBookFormPage } from "./pages/AdminBookFormPage";
import { AdminBooksPage } from "./pages/AdminBooksPage";
import { AdminDashboardPage } from "./pages/AdminDashboardPage";
import { AdminUsersPage } from "./pages/AdminUsersPage";
import { BookDetailPage } from "./pages/BookDetailPage";
import { BookmarksPage } from "./pages/BookmarksPage";
import { CatalogPage } from "./pages/CatalogPage";
import { NotFoundPage, ReaderHomePage } from "./pages/HomePages";
import { LibraryPage } from "./pages/LibraryPage";
import { LoginPage } from "./pages/LoginPage";
import { ReadPage } from "./pages/ReadPage";
import { ReaderDashboardPage } from "./pages/ReaderDashboardPage";
import { SignupPage } from "./pages/SignupPage";

export function App() {
  return (
    <AuthProvider>
      <ToastProvider>
        <Routes>
          <Route element={<Layout />}>
            <Route element={<RedirectIfSignedIn />}>
              <Route path="/login" element={<LoginPage />} />
              <Route path="/signup" element={<SignupPage />} />
            </Route>
            <Route element={<RequireRole role="READER" />}>
              <Route path="/" element={<ReaderHomePage />} />
              <Route path="/books" element={<CatalogPage />} />
              <Route path="/books/:id" element={<BookDetailPage />} />
              <Route path="/read/:id" element={<ReadPage />} />
              <Route path="/library" element={<LibraryPage />} />
              <Route path="/bookmarks" element={<BookmarksPage />} />
              <Route path="/dashboard" element={<ReaderDashboardPage />} />
            </Route>
            <Route element={<RequireRole role="ADMIN" />}>
              <Route path="/admin" element={<AdminDashboardPage />} />
              <Route path="/admin/books" element={<AdminBooksPage />} />
              <Route path="/admin/books/new" element={<AdminBookFormPage />} />
              <Route path="/admin/books/:id" element={<AdminBookFormPage />} />
              <Route path="/admin/users" element={<AdminUsersPage />} />
            </Route>
            <Route path="*" element={<NotFoundPage />} />
          </Route>
        </Routes>
      </ToastProvider>
    </AuthProvider>
  );
}
