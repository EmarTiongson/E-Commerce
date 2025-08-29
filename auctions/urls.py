""" import path to be able to create routes"""
from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("create", views.create, name="create"),
    path("<int:listing_id>", views.display_listing, name="listing"),
    path("watchlist", views.watchlist, name="watchlist"),
    path("categories",views.categories, name="categories"),
    path("categories/<int:category_id>", views.category_listings, name="category_listings"),
    path("bid/<int:listing_id>", views.bid, name="bid"),
    path("close/<int:listing_id>",views.close, name="close"),
    path("closed", views.closed, name="closed")
]
