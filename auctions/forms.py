from django import forms
from .models import Auction, Bid

#use ModelForm to inherit fields of a model 
class AuctionForm(forms.ModelForm):

    """
    import the Auction class in models to directly create form
    that contains the fields from that model
    """
    class Meta:
        model = Auction
        #use '__all__' to use all fields of class Auction
        fields = fields = ['title', 'description', 'starting_bid', 'url', 'category']
