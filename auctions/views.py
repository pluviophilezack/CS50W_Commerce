from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required

from .models import User, Listing, Bid, Comment, Category
from .forms import CreateListingForm, BidForItem, CommentForItem


def index(request):
    items = Listing.objects.filter(is_active=True) 

    categories_set = Category.objects.filter(attached_item__in=items).values_list("label", flat=True).distinct().order_by("label")
    print(f"cat set: {categories_set}")
    
    category_label = request.GET.get("category")
    # if with label
    if category_label:
        items = Listing.objects.filter(is_active=True, categories__label=category_label) # Find the item with the category_label
    # else without label: Already store all items in variable, items

    return render(request, "auctions/index.html", {
        "categories_set": categories_set,
        "items": items
    })

def closed_listings(request):
    items = Listing.objects.filter(is_active=False)
    return render(request, "auctions/closed_listings.html", {
        "items": items
    })

def login_view(request):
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

@login_required
def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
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
def create_listing(request):
    if request.method == "POST":
        form = CreateListingForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"]
            description = form.cleaned_data["description"]
            image = form.cleaned_data["image"]
            bid = form.cleaned_data["bid"]

            new_listing = Listing(
                title=title,
                description=description,
                image=image, 
                consignor=request.user
            )
            new_listing.save()

            new_bid = Bid(
                item=new_listing,
                bidder=request.user,
                bid=bid
            )
            new_bid.save()

            # Label category to this new listing
            selected_categories = form.cleaned_data["category"]
            for category in selected_categories:
                new_listing.categories.add(category)

        return HttpResponseRedirect(reverse("listing", kwargs={'title':title}))
        
    else:
        return render(request, "auctions/create_listing.html", {
            "form": CreateListingForm()
        })



def listing(request, title):
    # Accessing data
    item = get_object_or_404(Listing, title=title)
    all_bids = item.bid_histories.order_by("-bid")
    current_price = all_bids.first()
    print(f"current_price:{current_price}" )
    bid_histories = all_bids[1:]

    # Accessing comments
    comments = item.list_comments.all()

    # Check wether is in watch list
    try:
        is_in_watchlist = True if request.user.watchlist.filter(pk=item.id).exists() else False
    except AttributeError:
        # Not log in: the page still show the same as log in user
        is_in_watchlist = False

    # Auction close
    if item.is_active == False:
        # Find which bidder win
        highest_price = item.bid_histories.order_by("-bid").first()
        winner = highest_price.bidder
        is_successful_bidder = False
        if request.user == winner:
            is_successful_bidder = True
        return render(request, "auctions/closed_listing.html", {
            "highest_price": highest_price.bid,
            "is_successful_bidder" : is_successful_bidder,
            "item": item,
            "bid_histories": bid_histories,
            "comments": comments,
            "comment_form": CommentForItem(),
            "is_in_watchlist": is_in_watchlist
        })

    # Auction open
    else:        
        # Render consignor page
        if request.user == item.consignor:
            is_consignor = True
            return render(request, "auctions/listing.html", {
                "is_consignor": is_consignor,
                "item": item,
                "current_price": current_price,
                "bid_histories": bid_histories,
                "comments": comments,
                "comment_form": CommentForItem(),
                "is_in_watchlist": is_in_watchlist
            })
        # Render bidder page
        else:
            is_consignor = False
            return render(request, "auctions/listing.html", {
                "is_consignor": is_consignor,
                "item": item,
                "bid_form": BidForItem(current_price=current_price),
                "current_price": current_price,
                "bid_histories": bid_histories,
                "comments": comments,
                "comment_form": CommentForItem(),
                "is_in_watchlist": is_in_watchlist
            })

@login_required
def bid(request, item_id):
    if request.method =="POST":
        item = get_object_or_404(Listing, pk=item_id)

        all_bids = item.bid_histories.order_by("-bid")
        current_price = all_bids.first().bid
        print(f"current_price:{current_price}" )
        bid_histories = all_bids[1:]

        comments = item.list_comments.all()

        # NOTICE
        highest_bid_obj = item.bid_histories.order_by("-bid").first()
        current_price = highest_bid_obj.bid
        form = BidForItem(request.POST, current_price=current_price)

        if form.is_valid():
            bid = form.cleaned_data["bid"]
            new_bid = Bid(
                item = item,
                bidder = request.user,
                bid = bid
            )
            new_bid.save()
            return HttpResponseRedirect(reverse("listing", kwargs={'title':item.title}))
        else:
            return render(request, "auctions/listing.html", {
            "item": item,
            "bid_form": form, # 這裡的 form 裡面現在有 ValidationError 的訊息了
            "current_price": current_price,
            "bid_histories": bid_histories,
            "is_consignor": (request.user == item.consignor),
            "comments": comments
            })

@login_required
def deal(request, item_id):
    if request.method =="POST":
        item = get_object_or_404(Listing, pk=item_id)
        item.is_active = False
        item.save()
    return HttpResponseRedirect(reverse("listing", kwargs={'title':item.title}))
    
@login_required
def comment(request, item_id):
    if request.method == "POST":
        item = get_object_or_404(Listing, pk=item_id)
        form = CommentForItem(request.POST)
        if form.is_valid():
            content = form.cleaned_data["content"]
            new_comment = Comment(
                reviewer = request.user,
                item = item,
                content = content
            )

            new_comment.save()
        
    return HttpResponseRedirect(reverse("listing", kwargs={'title':item.title}))

@login_required
def watchlist(request):
    if request.method == "POST":
        item_id = request.POST.get("item_id")
        item = get_object_or_404(Listing, pk=item_id)

        # 此處的 request.user.watchlist已限定user_id，filter pk指的必定是listing id
        if request.user.watchlist.filter(pk=item_id).exists():
            request.user.watchlist.remove(item)
        else:
            request.user.watchlist.add(item)

        previous_url = request.headers.get("Referer", reverse("watchlist"))
        return HttpResponseRedirect(previous_url)

    else:
    # watchlist of current user (It is Listing's queryset)
        user_watchlist = request.user.watchlist.filter(is_active=True)

        return render(request, "auctions/watchlist.html", {
            "items": user_watchlist
        })

