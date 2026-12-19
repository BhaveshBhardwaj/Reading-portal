from functools import cache
from typing import Any

from rest_framework import serializers
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class PortalPagination(PageNumberPagination):
    """Page-number paging with a hard cap on page size (NFR-005)."""

    page_size = 12
    page_size_query_param = "page_size"
    max_page_size = 50

    def get_paginated_response(self, data: Any) -> Response:
        if self.page is None:
            raise RuntimeError("get_paginated_response called before paginate_queryset")
        return Response(
            {
                "count": self.page.paginator.count,
                "page": self.page.number,
                "page_size": self.get_page_size(self.request) if self.request else self.page_size,
                "total_pages": self.page.paginator.num_pages,
                "results": data,
            }
        )


@cache
def paginated(item: type[serializers.Serializer[Any]]) -> type[serializers.Serializer[Any]]:
    """The OpenAPI description of one page of ``item`` objects (documentation only)."""

    class Page(serializers.Serializer[Any]):
        count = serializers.IntegerField()
        page = serializers.IntegerField()
        page_size = serializers.IntegerField()
        total_pages = serializers.IntegerField()
        results = item(many=True)

    Page.__name__ = f"Paginated{item.__name__.removesuffix('Serializer')}List"
    return Page
