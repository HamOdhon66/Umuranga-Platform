from django import forms
from .models import Profile, Post, Tag
class ProfileForm(forms.ModelForm):
    class Meta:
        model =Profile
        fields = ["bio","location", "birth_date"]
        widgets ={
            "birth_date": forms.DateInput(attrs={"type":"date"}),
        }

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        # "author" is left out: the view sets it from the URL
        fields = ["title", "content"]
        widgets = {
            # one tick box per tag (instead of a list)
            "tags": forms.CheckboxSelectMultiple,
        }
class TagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = ["name"]

