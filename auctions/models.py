from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models

class Listing(models.Model):
    title = models.CharField(max_length=64, null=False, blank=False, unique=True)
    description = models.TextField(null=False, blank=False)
    image = models.URLField(null=True, blank=True, help_text="Please provide a URL for the image.")
    is_active = models.BooleanField(null=False, default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    consignor = models.ForeignKey('User', on_delete=models.CASCADE, related_name="items")

    def __str__(self):
        return f"{self.title} {self.description} {self.is_active}"

class User(AbstractUser):
    watchlist = models.ManyToManyField('Listing', blank=True, related_name="watched_by_users")

    def __str__(self):
        return f"{self.username} {self.email}"

class Bid(models.Model):
    item = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="bid_histories")
    bidder = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_bids")
    bid = models.DecimalField(max_digits=15, decimal_places=2, null=False, blank=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.item.title} {self.bidder.username} {self.bid}"

class Comment(models.Model):
    reviewer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="user_comments")
    item = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="list_comments")
    content = models.TextField(null=False, blank=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        reviewer_name = self.reviewer.username if self.reviewer else "Anonymous"
        return f"{reviewer_name} {self.item.title} {self.content}"

class Category(models.Model):
    label = models.CharField(max_length=64, null=False, blank=False, unique=False)
    attached_item = models.ManyToManyField(Listing, related_name="categories", blank=True)

    def __str__(self):
        return f"{self.label}"





