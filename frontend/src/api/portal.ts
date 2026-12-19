import { apiJson, apiRequest } from "./client";
import type { components } from "./schema";

type S = components["schemas"];
export type BookSummary = S["BookSummary"];
export type BookDetail = S["BookDetail"];
export type LibraryItem = S["LibraryItem"];
export type LibraryStatus = LibraryItem["status"];
export type OpenBook = S["OpenBook"];
export type ReaderPage = S["ReaderPage"];
export type Bookmark = S["Bookmark"];
export type ReaderDashboard = S["ReaderDashboard"];
export type AdminDashboard = S["AdminDashboard"];
export type AdminBookList = S["AdminBookList"];
export type AdminBookDetail = S["AdminBookDetail"];
export type AdminUser = S["AdminUser"];
export type BookWrite = S["BookWrite"];
export type Paged<T> = {
  count: number;
  page: number;
  page_size: number;
  total_pages: number;
  results: T[];
};

function query(params: Record<string, string | number | undefined>): string {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== "") {
      search.set(key, String(value));
    }
  }
  const text = search.toString();
  return text === "" ? "" : `?${text}`;
}

// Reader: catalog
export const listBooks = (
  p: { q?: string; category?: string; sort?: string; page?: number },
  signal?: AbortSignal,
) => apiJson<Paged<BookSummary>>(`/api/books/${query(p)}`, { signal });
export const listCategories = (signal?: AbortSignal) =>
  apiJson<{ categories: string[] }>("/api/books/categories/", { signal });
export const getBook = (id: number, signal?: AbortSignal) =>
  apiJson<BookDetail>(`/api/books/${id}/`, { signal });
export const getPage = (id: number, n: number, signal?: AbortSignal) =>
  apiJson<ReaderPage>(`/api/books/${id}/pages/${n}/`, { signal });
export const openBook = (id: number) =>
  apiJson<OpenBook>(`/api/books/${id}/open/`, { method: "POST" });
export const purchaseBook = (id: number) =>
  apiJson<{ owned: boolean; price_paid: number }>(`/api/books/${id}/purchase/`, { method: "POST" });
export const rateBook = (id: number, value: number) =>
  apiJson<{ my_rating: number; rating_avg: number; rating_count: number }>(
    `/api/books/${id}/rating/`,
    { method: "PUT", body: { value } },
  );

// Reader: library and progress
export const listLibrary = (signal?: AbortSignal, status?: LibraryStatus) =>
  apiJson<LibraryItem[]>(`/api/library/${query({ status })}`, { signal });
export const addToLibrary = (bookId: number) =>
  apiJson<LibraryItem>("/api/library/", { method: "POST", body: { book_id: bookId } });
export const setStatus = (bookId: number, status: LibraryStatus) =>
  apiJson<LibraryItem>(`/api/library/${bookId}/`, { method: "PATCH", body: { status } });
export const removeFromLibrary = (bookId: number) =>
  apiRequest(`/api/library/${bookId}/`, { method: "DELETE" });
export const saveProgress = (bookId: number, page: number) =>
  apiJson<{ last_page: number; status: LibraryStatus; percent: number }>(
    `/api/library/${bookId}/progress/`,
    { method: "PUT", body: { page } },
  );

// Reader: bookmarks
export const listBookmarks = (signal?: AbortSignal, bookId?: number) =>
  apiJson<Bookmark[]>(`/api/bookmarks/${query({ book_id: bookId })}`, { signal });
export const addBookmark = (bookId: number, page: number, note: string) =>
  apiJson<Bookmark>("/api/bookmarks/", { method: "POST", body: { book_id: bookId, page, note } });
export const updateBookmark = (id: number, note: string) =>
  apiJson<Bookmark>(`/api/bookmarks/${id}/`, { method: "PATCH", body: { note } });
export const deleteBookmark = (id: number) =>
  apiRequest(`/api/bookmarks/${id}/`, { method: "DELETE" });

// Dashboards
export const readerDashboard = (signal?: AbortSignal) =>
  apiJson<ReaderDashboard>("/api/dashboard/reader/", { signal });
export const adminDashboard = (signal?: AbortSignal) =>
  apiJson<AdminDashboard>("/api/dashboard/admin/", { signal });

// Admin: books
export const adminListBooks = (
  p: { q?: string; category?: string; page?: number },
  signal?: AbortSignal,
) => apiJson<Paged<AdminBookList>>(`/api/admin/books/${query(p)}`, { signal });
export const adminGetBook = (id: number, signal?: AbortSignal) =>
  apiJson<AdminBookDetail>(`/api/admin/books/${id}/`, { signal });
export const adminSaveBook = (id: number | null, body: BookWrite) =>
  apiJson<AdminBookDetail>(id === null ? "/api/admin/books/" : `/api/admin/books/${id}/`, {
    method: id === null ? "POST" : "PUT",
    body,
  });
export const adminDeleteBook = (id: number) =>
  apiRequest(`/api/admin/books/${id}/`, { method: "DELETE" });

// Admin: users
export type UserInput = {
  name?: string;
  email?: string;
  role?: AdminUser["role"];
  password?: string;
};
export const adminListUsers = (
  p: { q?: string; role?: string; page?: number },
  signal?: AbortSignal,
) => apiJson<Paged<AdminUser>>(`/api/admin/users/${query(p)}`, { signal });
export const adminCreateUser = (body: UserInput) =>
  apiJson<AdminUser>("/api/admin/users/", { method: "POST", body });
export const adminUpdateUser = (id: number, body: UserInput) =>
  apiJson<AdminUser>(`/api/admin/users/${id}/`, { method: "PATCH", body });
export const adminDeleteUser = (id: number) =>
  apiRequest(`/api/admin/users/${id}/`, { method: "DELETE" });
