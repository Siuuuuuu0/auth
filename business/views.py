from rest_framework.response import Response
from rest_framework.views import APIView

from authorization.permissions import require_permission


class DocumentsListView(APIView):
    permission_classes = [require_permission("documents:read")]

    def get(self, request):
        return Response(
            {
                "resource": "documents",
                "items": [
                    {"id": 1, "title": "Договор поставки №12"},
                    {"id": 2, "title": "Акт сверки за Q1"},
                ],
            }
        )


class DocumentsCreateView(APIView):
    permission_classes = [require_permission("documents:create")]

    def post(self, request):
        return Response(
            {"resource": "documents", "created": True, "title": request.data.get("title", "Новый документ")},
            status=201,
        )


class OrdersListView(APIView):
    permission_classes = [require_permission("orders:read")]

    def get(self, request):
        return Response(
            {
                "resource": "orders",
                "items": [
                    {"id": 101, "status": "new", "amount": 15000},
                    {"id": 102, "status": "shipped", "amount": 3200},
                ],
            }
        )


class ReportsListView(APIView):
    permission_classes = [require_permission("reports:read")]

    def get(self, request):
        return Response(
            {
                "resource": "reports",
                "items": [
                    {"id": "r-1", "name": "Отчёт по продажам"},
                    {"id": "r-2", "name": "Отчёт по складу"},
                ],
            }
        )
