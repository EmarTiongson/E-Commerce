"""
import AbstractUsers to allow User model to inherit fields like username, email, and password
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Allows users to be created using the fields inherited from AbstractUser
    """
    pass

class Category(models.Model):
    """
    Category model to be used by superadmin in creating categories using /admin
    """
    name = models.CharField(max_length=64, unique=True)

    def __str__(self):
        return f"{self.name}"


#auction listings
class Auction(models.Model):
    """
    The main model for listings, contains fields for every listing
    category field is a foreignkey from class Category
    watcher field is a ManyToManyField to allow a listing to be into multiple watchlist of users
    owner is a foreignkey from class User that is used to check 
    if the user logged in is also the owner of a listing
    """
    title = models.CharField(max_length=64, blank=False, null=False)
    description = models.TextField()
    starting_bid = models.FloatField()
    url = models.URLField(blank=True, max_length=200, null=True)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="listings")
    
    activity = models.BooleanField(default=True)
    #to allow user to add multiple listings to watchlist
    watcher = models.ManyToManyField(User, blank=True, related_name="watchlist")
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="auctions")

    def __str__(self):
        return f"{self.title}"


class Bid(models.Model):
    """
    Used for posting bid on an active listing
    """
    listing = models.ForeignKey(Auction, on_delete=models.CASCADE, related_name="bids")
    bidder = models.ForeignKey(User, on_delete=models.CASCADE, related_name="bids")
    bid_amount = models.FloatField()

    def __str__(self):
        return f"{self.bidder} - {self.bid_amount} on {self.listing}"



class Comment(models.Model):
    """
    Used for posting comments on listing
    """
    listing = models.ForeignKey(Auction, on_delete=models.CASCADE, related_name="comments")
    commenter = models.ForeignKey(User, on_delete=models.CASCADE, related_name="comments")
    comment = models.TextField()

    def __str__(self):
        return f"{self.commenter} on {self.listing}: {self.comment}"