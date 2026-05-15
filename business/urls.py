from django.urls import path

from business.views import (
    DocumentsCreateView,
    DocumentsListView,
    OrdersListView,
    ReportsListView,
)

urlpatterns = [
    path("documents/", DocumentsListView.as_view()),
    path("documents/create/", DocumentsCreateView.as_view()),
    path("orders/", OrdersListView.as_view()),
    path("reports/", ReportsListView.as_view()),
]
