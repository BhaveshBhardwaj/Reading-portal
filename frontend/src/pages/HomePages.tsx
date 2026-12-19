import { useAuth } from "../auth/AuthContext";

function usePersonName(): string {
  const { state } = useAuth();
  return state.status === "authenticated" ? state.user.name : "";
}

export function ReaderHomePage() {
  const name = usePersonName();
  return (
    <section aria-labelledby="reader-home-heading">
      <h1 id="reader-home-heading">Welcome, {name}</h1>
      <p>Browsing, reading and your library arrive in the next milestones.</p>
    </section>
  );
}

export function AdminHomePage() {
  const name = usePersonName();
  return (
    <section aria-labelledby="admin-home-heading">
      <h1 id="admin-home-heading">Admin: {name}</h1>
      <p>Book and user management and the usage dashboard arrive in the next milestones.</p>
    </section>
  );
}

export function NotFoundPage() {
  return (
    <section aria-labelledby="not-found-heading">
      <h1 id="not-found-heading">Page not found</h1>
    </section>
  );
}
