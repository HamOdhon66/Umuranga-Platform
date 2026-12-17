from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import JobRequest, Review, ServiceCategory, WorkerProfile


class SignUpForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, label='Full name')
    email = forms.EmailField()
    role = forms.ChoiceField(choices=[('client', 'I need a service'), ('worker', 'I offer a service')])
    location = forms.CharField(max_length=100, initial='Kigali')
    phone = forms.CharField(max_length=24, required=False)
    categories = forms.ModelMultipleChoiceField(queryset=ServiceCategory.objects.none(), required=False, widget=forms.CheckboxSelectMultiple)
    bio = forms.CharField(max_length=700, required=False, widget=forms.Textarea(attrs={'rows': 3}))
    years_experience = forms.IntegerField(min_value=0, max_value=70, initial=1, required=False)
    hourly_rate = forms.IntegerField(min_value=0, initial=5000, required=False, label='Typical hourly rate (RWF)')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'email', 'role', 'location', 'phone', 'categories')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['categories'].queryset = ServiceCategory.objects.all()
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('role') == 'worker' and not cleaned.get('categories'):
            self.add_error('categories', 'Choose at least one service you provide.')
        return cleaned


class WorkerProfileForm(forms.ModelForm):
    class Meta:
        model = WorkerProfile
        fields = ('bio', 'years_experience', 'hourly_rate', 'is_available', 'categories')
        widgets = {'bio': forms.Textarea(attrs={'rows': 4}), 'categories': forms.CheckboxSelectMultiple}


class JobRequestForm(forms.ModelForm):
    class Meta:
        model = JobRequest
        fields = ('title', 'category', 'description', 'location')
        widgets = {'description': forms.Textarea(attrs={'rows': 5})}


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ('rating', 'comment')
        widgets = {'rating': forms.Select(choices=[(n, f'{n} out of 5') for n in range(5, 0, -1)])}
