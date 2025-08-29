from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib import messages
from .models import *
from .forms import AuctionForm, CommentForm

def index(request):
    """
    Landing page, displays active listings
    """
    listings = Auction.objects.exclude(activity=False)
    return render(request, "auctions/index.html",{
        "listings": listings
    })


def login_view(request):
    """
    Handles user authentication upon log in
    loads the index if user is authenticated
    """
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")


def logout_view(request):
    """
    Logs the user out and displays the landing page
    """
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    """
    Handles registration of new user
    """
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")
    


@login_required
def create(request):
    """
    if request method is POST
    fetch the data from the form
    check the validity and save the form
    redirect to index to view active listings after form submission
    """
    if request.method == "POST":
        #get object from form
        form = AuctionForm(request.POST)
        if form.is_valid():
            #save the listing to the db
            listing = form.save(commit=False)
            listing.owner = request.user
            listing.save()
            return HttpResponseRedirect(reverse("index"))
    else:
        #if GET method, render blank form
        form = AuctionForm()
    return render(request, "auctions/create.html",{"form":form})


def display_listing(request, listing_id):
    """
    takes listing_id as parameter
    responsible for displaying individual listings
    responsible for displaying the highest bidder
    responsible for displaying comments on listings
    """
    listing = Auction.objects.get(pk=listing_id) 

    winner = None
    #checks if the listing is not active
    if not listing.activity:
        #get the highest bid by arranging the bids on a listing then getting the first bid
        highest_bid = listing.bids.order_by('-bid_amount').first()
        #if there is a bid on a listing
        if highest_bid:
            winner = highest_bid.bidder

        #if there is no bid on a listing
        # winner = None

    
    #adds a comment on a listing
    if request.method == "POST":
        #gets data from form
        form = CommentForm(request.POST)
        if form.is_valid():
            #saving the comment to db
            comment = form.save(commit=False)
            comment.listing = listing
            comment.commenter = request.user
            comment.save()
            #redirect back to listing that will also go to this function
            return redirect("listing", listing_id = listing.id)
    else:
        form = CommentForm()

    #get all the comments of a listing using the related name =comments
    comments = listing.comments.all()


    return render(request, "auctions/listing.html",{
        "listing":listing,
        "winner": winner,
        "form":form,
        "comments":comments
    })


def watchlist(request):
    """
    allows user to add and remove a listing from the watchlist
    """
    if request.method == "POST":
        listing_id = request.POST.get("listing_id")
        action = request.POST.get("action")

        if listing_id:
            listing = Auction.objects.get(pk=listing_id)

            #checks what action is triggered
            if action == "remove":
                #removes the current listing from user.watchlist
                request.user.watchlist.remove(listing)
                return HttpResponseRedirect(reverse("watchlist"))
            
            #adds the current listing to the user.watchlist
            elif action == "add":
                 request.user.watchlist.add(listing)
                 
    #use related name to get all the auction listings currently in the watchlist of user
    return render(request, "auctions/watchlist.html",
                        {"listings":request.user.watchlist.all()})


def categories(request):
    """
    Displays all the available categories 
    """
    categories = Category.objects.all()
    return render(request, "auctions/categories.html",{
        "categories": categories
    })

def category_listings(request, category_id):
    """
    Displays all the active listings of a specific listing
    """
    category = Category.objects.get(pk=category_id)
    #use related name = listings in category foreign key
    listings = category.listings.filter(activity=True)
    return render(request,"auctions/index.html",{
        "category":category, "listings":listings
    })


@login_required
def bid(request,listing_id):

    """
    contains the logic for bidding like checking if the bid is higher than the current price
    """
    listing = Auction.objects.get(id =listing_id)

    if request.user == listing.owner:
        messages.error(request, "You cannot place a bid on your own listing.")
        return redirect("listings", listing_id = listing.id)
    
    if request.method == "POST":
        #get value from the form
        amount = float(request.POST.get("bid"))
        #get the listing object
        

        # check the current highest bid of listing using related name = bids, -bid_amount for reverse
        highest_bid = listing.bids.order_by('-bid_amount').first()
        # if there is a current bid
        if highest_bid:
            min_bid = highest_bid.bid_amount
        #get the starting price
        else:
            min_bid = listing.starting_bid
        #check if the bid is greater than the current price
        if amount > min_bid:
            #create new Bid object
            new_bid = Bid.objects.create(
                listing = listing,
                bidder = request.user,
                bid_amount = amount
            )
            messages.success(request, "Your bid was placed successfully!")
        else:
            messages.error(request, f" Your bid must be higher than the current price (${min_bid}).")

    return redirect("listing", listing_id = listing.id)



def close(request, listing_id):
    """
    Closes a listing making it inactive
    """
    if request.method == "POST":
        listing = Auction.objects.get(pk=listing_id)
        listing.activity = False
        listing.save()

        return HttpResponseRedirect(reverse("index"))
    

def closed(request):
    """
    Displays all the closed listings
    """
    listings = Auction.objects.filter(activity=False)
    return render (request, "auctions/closed_listings.html",{
        "listings":listings
    })
