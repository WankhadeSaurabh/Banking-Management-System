from django.urls import path

from .views import (
    home_view,
    register_view,
    login_view,
    logout_view,
    dashboard_view,
)

urlpatterns = [
    # HOME PAGE
    path("", home_view, name="home"),

    # AUTHENTICATION
    path("register/", register_view, name="register"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),

    # DASHBOARD
    path("dashboard/", dashboard_view, name="dashboard"),
]