import { useCallback, useState } from "react";
import type { FormEvent } from "react";
import { useNavigate, useParams } from "react-router";

import { ApiError } from "../api/client";
import { adminGetBook, adminSaveBook } from "../api/portal";
import { Cover, ErrorNote, Loaded } from "../components/Common";
import { FormField } from "../components/FormField";
import { useResource } from "../hooks/useResource";

const BUNDLED_COVERS = [
  ["/covers/alice.svg", "Alice in Wonderland"],
  ["/covers/sherlock.svg", "Sherlock Holmes"],
  ["/covers/pride.svg", "Pride and Prejudice"],
  ["/covers/frankenstein.svg", "Frankenstein"],
  ["/covers/timemachine.svg", "The Time Machine"],
  ["/covers/dracula.svg", "Dracula"],
] as const;

type PageDraft = { key: number; chapter_title: string; text: string };
let nextKey = 1;
const blankPage = (): PageDraft => ({ key: nextKey++, chapter_title: "", text: "" });

function BookForm({
  id,
  initial,
}: {
  id: number | null;
  initial: {
    title: string;
    author: string;
    category: string;
    cover_url: string;
    description: string;
    price: string;
    pages: PageDraft[];
  };
}) {
  const navigate = useNavigate();
  const [title, setTitle] = useState(initial.title);
  const [author, setAuthor] = useState(initial.author);
  const [category, setCategory] = useState(initial.category);
  const [coverUrl, setCoverUrl] = useState(initial.cover_url);
  const [description, setDescription] = useState(initial.description);
  const [price, setPrice] = useState(initial.price);
  const [pages, setPages] = useState(initial.pages);
  const [fields, setFields] = useState<Readonly<Record<string, readonly string[]>>>({});
  const [error, setError] = useState<ApiError | null>(null);
  const [pending, setPending] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setPending(true);
    setFields({});
    setError(null);
    try {
      await adminSaveBook(id, {
        title,
        author,
        category,
        cover_url: coverUrl,
        description,
        price: Number(price === "" ? "0" : price),
        pages: pages.map((p) => ({ chapter_title: p.chapter_title, text: p.text })),
      });
      void navigate("/admin/books");
    } catch (caught) {
      if (caught instanceof ApiError && Object.keys(caught.fields).length > 0) {
        setFields(caught.fields);
      } else {
        setError(caught instanceof ApiError ? caught : null);
      }
      setPending(false);
    }
  }

  function patch(key: number, change: Partial<PageDraft>) {
    setPages(pages.map((p) => (p.key === key ? { ...p, ...change } : p)));
  }

  return (
    <form onSubmit={(event) => void submit(event)}>
      <FormField
        label="Title"
        required
        maxLength={200}
        errors={fields.title}
        value={title}
        onChange={(e) => {
          setTitle(e.target.value);
        }}
      />
      <FormField
        label="Author"
        required
        maxLength={120}
        errors={fields.author}
        value={author}
        onChange={(e) => {
          setAuthor(e.target.value);
        }}
      />
      <FormField
        label="Category"
        required
        maxLength={60}
        errors={fields.category}
        value={category}
        onChange={(e) => {
          setCategory(e.target.value);
        }}
      />
      <label>
        Description (optional)
        <textarea
          rows={3}
          maxLength={1000}
          value={description}
          onChange={(e) => {
            setDescription(e.target.value);
          }}
        />
      </label>
      {fields.description !== undefined ? (
        <p className="form-error">{fields.description.join(" ")}</p>
      ) : null}
      <div className="cover-picker">
        <Cover
          url={coverUrl.trim()}
          title={title.trim() === "" ? "Untitled" : title}
          author={author}
          large
        />
        <div>
          <label>
            Use a bundled cover
            <select
              value=""
              onChange={(e) => {
                if (e.target.value !== "") {
                  setCoverUrl(e.target.value);
                }
              }}
            >
              <option value="">Choose…</option>
              {BUNDLED_COVERS.map(([path, name]) => (
                <option key={path} value={path}>
                  {name}
                </option>
              ))}
            </select>
          </label>
          <p className="hint">
            Or paste an image address below. With no cover, a typeset one is made from the title.
          </p>
        </div>
      </div>
      <label>
        Price in rupees (0 makes the book free)
        <input
          type="number"
          min={0}
          max={99999}
          step="0.01"
          value={price}
          onChange={(e) => {
            setPrice(e.target.value);
          }}
        />
      </label>
      {fields.price !== undefined ? <p className="form-error">{fields.price.join(" ")}</p> : null}
      <FormField
        label="Cover image URL or /covers/ path (optional)"
        maxLength={500}
        errors={fields.cover_url}
        value={coverUrl}
        onChange={(e) => {
          setCoverUrl(e.target.value);
        }}
      />
      <h2>Pages ({pages.length})</h2>
      {fields.pages !== undefined ? (
        <p className="form-error" role="alert">
          {fields.pages.join(" ")}
        </p>
      ) : null}
      {pages.map((p, index) => (
        <fieldset key={p.key} className="page-editor">
          <legend>Page {index + 1}</legend>
          <label>
            Chapter title (optional)
            <input
              maxLength={120}
              value={p.chapter_title}
              onChange={(e) => {
                patch(p.key, { chapter_title: e.target.value });
              }}
            />
          </label>
          <label>
            Text
            <textarea
              required
              rows={5}
              maxLength={10000}
              value={p.text}
              onChange={(e) => {
                patch(p.key, { text: e.target.value });
              }}
            />
          </label>
          <button
            type="button"
            disabled={pages.length === 1}
            onClick={() => {
              setPages(pages.filter((x) => x.key !== p.key));
            }}
          >
            Remove page {index + 1}
          </button>
        </fieldset>
      ))}
      <p>
        <button
          type="button"
          onClick={() => {
            setPages([...pages, blankPage()]);
          }}
        >
          Add a page
        </button>
      </p>
      {error !== null ? <ErrorNote error={error} /> : null}
      <button type="submit" disabled={pending}>
        {pending ? "Saving…" : "Save book"}
      </button>
    </form>
  );
}

function EditBook({ id }: { id: number }) {
  const book = useResource(useCallback((signal) => adminGetBook(id, signal), [id]));
  return (
    <Loaded resource={book} notFound="This book no longer exists.">
      {(b) => (
        <BookForm
          id={id}
          initial={{
            title: b.title,
            author: b.author,
            category: b.category,
            cover_url: b.cover_url,
            description: b.description,
            price: String(b.price),
            pages: b.pages.map((p) => ({
              key: nextKey++,
              chapter_title: p.chapter_title,
              text: p.text,
            })),
          }}
        />
      )}
    </Loaded>
  );
}

export function AdminBookFormPage() {
  const raw = useParams().id;
  const [first] = useState(() => [blankPage()]);
  return (
    <section aria-labelledby="book-form-heading">
      <h1 id="book-form-heading">{raw === undefined ? "New book" : "Edit book"}</h1>
      {raw === undefined ? (
        <BookForm
          id={null}
          initial={{
            title: "",
            author: "",
            category: "",
            cover_url: "",
            description: "",
            price: "0",
            pages: first,
          }}
        />
      ) : (
        <EditBook id={Number(raw)} />
      )}
    </section>
  );
}
