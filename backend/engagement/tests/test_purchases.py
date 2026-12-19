from decimal import Decimal

import pytest
from rest_framework.test import APIClient

from accounts.models import User
from catalog.tests.helpers import book_payload, call, login, make_book
from engagement.models import Purchase
from reading.models import LibraryEntry

pytestmark = pytest.mark.django_db


def _paid_book(price: str = "199.00"):  # type: ignore[no-untyped-def]
    book = make_book(title="Paid", pages=3)
    book.price = Decimal(price)
    book.save()
    return book


def test_a_paid_book_cannot_be_read_until_it_is_bought(client: APIClient, reader: User) -> None:
    book = _paid_book()
    login(client, reader)

    for response in (
        call(client, "post", f"/api/books/{book.pk}/open/"),
        client.get(f"/api/books/{book.pk}/pages/1/"),
    ):
        assert response.status_code == 402
        assert response.json()["error"]["code"] == "purchase_required"
    assert not LibraryEntry.objects.filter(user=reader, book=book, first_opened_at__isnull=False)

    bought = call(client, "post", f"/api/books/{book.pk}/purchase/")
    assert bought.status_code == 201
    assert Decimal(str(bought.json()["price_paid"])) == Decimal("199.00")
    assert call(client, "post", f"/api/books/{book.pk}/open/").status_code == 200
    assert client.get(f"/api/books/{book.pk}/pages/1/").status_code == 200


def test_buying_twice_charges_once_and_adds_the_book_to_the_library(
    client: APIClient, reader: User
) -> None:
    book = _paid_book()
    login(client, reader)

    first = call(client, "post", f"/api/books/{book.pk}/purchase/")
    again = call(client, "post", f"/api/books/{book.pk}/purchase/")

    assert (first.status_code, again.status_code) == (201, 200)
    assert Purchase.objects.filter(user=reader, book=book).count() == 1
    assert LibraryEntry.objects.filter(user=reader, book=book).exists()


def test_the_price_paid_is_kept_when_the_price_changes_later(
    client: APIClient, reader: User, admin: User
) -> None:
    book = _paid_book("100.00")
    login(client, reader)
    call(client, "post", f"/api/books/{book.pk}/purchase/")
    book.price = Decimal("500.00")
    book.save()

    assert Purchase.objects.get(user=reader).price_paid == Decimal("100.00")
    assert call(client, "post", f"/api/books/{book.pk}/open/").status_code == 200


def test_free_books_need_no_purchase_and_ownership_is_per_reader(
    client: APIClient, reader: User
) -> None:
    free = make_book(title="Free")
    paid = _paid_book()
    other = User.objects.create_user("o@example.test", "O", "correct-horse-battery")
    Purchase.objects.create(user=other, book=paid, price_paid=paid.price)
    login(client, reader)

    rows = {b["title"]: b for b in client.get("/api/books/").json()["results"]}

    assert rows["Free"]["can_read"] is True
    assert rows["Paid"]["can_read"] is False
    assert rows["Paid"]["price"] == 199.0
    assert call(client, "post", f"/api/books/{free.pk}/open/").status_code == 200
    assert call(client, "post", f"/api/books/{paid.pk}/open/").status_code == 402


def test_admin_sets_the_price_and_sees_revenue(
    client: APIClient, admin: User, reader: User
) -> None:
    login(client, admin)
    created = call(client, "post", "/api/admin/books/", book_payload(price=149.5))
    assert created.status_code == 201
    assert created.json()["price"] == 149.5
    bad = call(client, "post", "/api/admin/books/", book_payload(price=-1))
    assert bad.status_code == 400
    book_id = created.json()["id"]
    Purchase.objects.create(user=reader, book_id=book_id, price_paid=Decimal("149.50"))

    body = client.get("/api/dashboard/admin/").json()

    assert (body["purchases"], body["revenue"]) == (1, 149.5)


def test_admins_cannot_buy(client: APIClient, admin: User) -> None:
    book = _paid_book()
    login(client, admin)

    assert call(client, "post", f"/api/books/{book.pk}/purchase/").status_code == 403
