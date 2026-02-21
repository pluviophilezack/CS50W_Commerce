from django import forms
from .models import Category
from django.core.exceptions import ValidationError

class CreateListingForm(forms.Form):
    title = forms.CharField(max_length=64, label="Title")
    description = forms.CharField(widget=forms.Textarea)
    image = forms.URLField(required=False)
    bid = forms.DecimalField(
        max_digits=15,
        decimal_places=2,
        label="Opening Price",
        min_value=0.01
    )

    category = forms.ModelMultipleChoiceField(
        queryset=Category.objects.all(),
        label="Label",
        widget=forms.CheckboxSelectMultiple
    ) 

class BidForItem(forms.Form):
    bid = forms.DecimalField(
        max_digits=15, 
        decimal_places=2, 
        label="Amount",
        min_value=0.01
    )

    # Validation of highest bid amount
    def __init__(self, *args, **kwargs):
        # Take out self.current_price
        self.current_price = kwargs.pop('current_price', 0)
        super(BidForItem, self).__init__(*args, **kwargs)

    def clean_bid(self):
        # 取得使用者填寫的值
        user_bid = self.cleaned_data.get("bid")
        print(user_bid, self.current_price)

        # 封裝邏輯：檢查是否高於目前價格
        if user_bid <= self.current_price:
            raise ValidationError(f"Bid should higher than ${self.current_price}")
        return user_bid

class CommentForItem(forms.Form):
    content = forms.CharField(widget=forms.Textarea(attrs={
        'placeholder': 'content',
        'aria-label' :'comment content'
    }))