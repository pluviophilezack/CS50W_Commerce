from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("closed_listings", views.closed_listings, name="closed_listings"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("create_listing", views.create_listing, name="create_listing"),
    path("bid/<int:item_id>", views.bid, name="bid"),
    path("deal/<int:item_id>", views.deal, name="deal"),
    path("comment/<int:item_id>", views.comment, name="comment"),
    path("watchlist", views.watchlist, name="watchlist"),
    path("listing/<str:title>", views.listing, name="listing"),
]
