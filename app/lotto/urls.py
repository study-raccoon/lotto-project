from django.urls import path
from . import views

urlpatterns = [
    # 사용자
    path("", views.home, name="home"),
    path("purchase/", views.purchase, name="purchase"),
    path("purchase/manual/", views.manual, name="manual"),
    path("purchase/auto/", views.auto, name="auto"),
    path("result/<uuid:ticket_id>/", views.result, name="result"),
    path("check/", views.check, name="check"),

    # 관리자
    path("admin-panel/login/", views.admin_login, name="admin_login"),
    path("admin-panel/logout/", views.admin_logout, name="admin_logout"),
    path("admin-panel/", views.admin_dashboard, name="admin_dashboard"),
    path("admin-panel/sales/", views.admin_sales, name="admin_sales"),
    path("admin-panel/draw/", views.admin_draw, name="admin_draw"),
    path("admin-panel/winners/", views.admin_winners, name="admin_winners"),
]
