import { useCallback, useState } from "react";
import type { FormEvent } from "react";

import { ApiError } from "../api/client";
import { adminCreateUser, adminDeleteUser, adminListUsers, adminUpdateUser } from "../api/portal";
import type { AdminUser } from "../api/portal";
import { ErrorNote, Loaded, Pager } from "../components/Common";
import { FormField } from "../components/FormField";
import { useResource } from "../hooks/useResource";

type Draft = {
  id: number | null;
  name: string;
  email: string;
  role: AdminUser["role"];
  password: string;
};
const EMPTY: Draft = { id: null, name: "", email: "", role: "READER", password: "" };

function UserForm({
  draft,
  onDone,
  onCancel,
}: {
  draft: Draft;
  onDone: () => void;
  onCancel: () => void;
}) {
  const [form, setForm] = useState(draft);
  const [fields, setFields] = useState<Readonly<Record<string, readonly string[]>>>({});
  const [error, setError] = useState<ApiError | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setFields({});
    setError(null);
    try {
      const body = {
        name: form.name,
        email: form.email,
        role: form.role,
        ...(form.password === "" ? {} : { password: form.password }),
      };
      if (form.id === null) {
        await adminCreateUser(body);
      } else {
        await adminUpdateUser(form.id, body);
      }
      onDone();
    } catch (caught) {
      if (caught instanceof ApiError && Object.keys(caught.fields).length > 0) {
        setFields(caught.fields);
      } else {
        setError(caught instanceof ApiError ? caught : null);
      }
    }
  }

  return (
    <form
      onSubmit={(event) => void submit(event)}
      aria-label={form.id === null ? "New user" : "Edit user"}
    >
      <h2>{form.id === null ? "New user" : "Edit user"}</h2>
      <FormField
        label="Name"
        required
        maxLength={100}
        errors={fields.name}
        value={form.name}
        onChange={(e) => {
          setForm({ ...form, name: e.target.value });
        }}
      />
      <FormField
        label="Email"
        type="email"
        required
        maxLength={254}
        errors={fields.email}
        value={form.email}
        onChange={(e) => {
          setForm({ ...form, email: e.target.value });
        }}
      />
      <label>
        Role
        <select
          value={form.role}
          onChange={(e) => {
            setForm({ ...form, role: e.target.value === "ADMIN" ? "ADMIN" : "READER" });
          }}
        >
          <option value="READER">Reader</option>
          <option value="ADMIN">Admin</option>
        </select>
      </label>
      {fields.role !== undefined ? <p className="form-error">{fields.role.join(" ")}</p> : null}
      <FormField
        label={form.id === null ? "Password" : "New password (leave empty to keep)"}
        type="password"
        autoComplete="new-password"
        required={form.id === null}
        minLength={8}
        maxLength={128}
        errors={fields.password}
        value={form.password}
        onChange={(e) => {
          setForm({ ...form, password: e.target.value });
        }}
      />
      {error !== null ? <ErrorNote error={error} /> : null}
      <button type="submit">Save</button>{" "}
      <button type="button" onClick={onCancel}>
        Cancel
      </button>
    </form>
  );
}

export function AdminUsersPage() {
  const [q, setQ] = useState("");
  const [applied, setApplied] = useState("");
  const [page, setPage] = useState(1);
  const [draft, setDraft] = useState<Draft | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  const users = useResource(
    useCallback((signal) => adminListUsers({ q: applied, page }, signal), [applied, page]),
  );

  async function remove(user: AdminUser) {
    if (
      !window.confirm(
        `Delete ${user.name}? Their library, progress, bookmarks and ratings are deleted too. This cannot be undone.`,
      )
    ) {
      return;
    }
    setError(null);
    try {
      await adminDeleteUser(user.id);
      users.reload();
    } catch (caught) {
      setError(caught instanceof ApiError ? caught : null);
    }
  }

  return (
    <section aria-labelledby="users-heading">
      <h1 id="users-heading">Users</h1>
      <form
        className="toolbar"
        role="search"
        onSubmit={(e) => {
          e.preventDefault();
          setPage(1);
          setApplied(q.trim());
        }}
      >
        <label>
          Search name or email
          <input
            type="search"
            maxLength={100}
            value={q}
            onChange={(e) => {
              setQ(e.target.value);
            }}
          />
        </label>
        <button type="submit">Search</button>
        <button
          type="button"
          onClick={() => {
            setDraft(EMPTY);
          }}
        >
          New user
        </button>
      </form>
      {draft !== null ? (
        <UserForm
          key={draft.id ?? "new"}
          draft={draft}
          onCancel={() => {
            setDraft(null);
          }}
          onDone={() => {
            setDraft(null);
            users.reload();
          }}
        />
      ) : null}
      {error !== null ? <ErrorNote error={error} /> : null}
      <Loaded resource={users}>
        {(result) =>
          result.results.length === 0 ? (
            <p>No users found.</p>
          ) : (
            <>
              <table>
                <thead>
                  <tr>
                    <th scope="col">Name</th>
                    <th scope="col">Email</th>
                    <th scope="col">Role</th>
                    <th scope="col">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {result.results.map((u) => (
                    <tr key={u.id}>
                      <td>{u.name}</td>
                      <td>{u.email}</td>
                      <td>{u.role === "ADMIN" ? "Admin" : "Reader"}</td>
                      <td>
                        <button
                          type="button"
                          onClick={() => {
                            setDraft({
                              id: u.id,
                              name: u.name,
                              email: u.email,
                              role: u.role,
                              password: "",
                            });
                          }}
                        >
                          Edit
                        </button>{" "}
                        <button type="button" onClick={() => void remove(u)}>
                          Delete
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <Pager page={result.page} totalPages={result.total_pages} onChange={setPage} />
            </>
          )
        }
      </Loaded>
    </section>
  );
}
