from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Job

class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['company', 'role', 'status', 'notes']
        widgets = {
            'company': forms.TextInput(attrs={'placeholder': 'e.g. Google'}),
            'role': forms.TextInput(attrs={'placeholder': 'e.g. Software Engineer'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Optional notes...'}),
        }

class SearchForm(forms.Form):
    query = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Search by company or role...'})
    )
    status_filter = forms.ChoiceField(
        choices=[('', 'All Statuses'), ('Applied', 'Applied'),
                 ('Interview', 'Interview'), ('Offered', 'Offered'), ('Rejected', 'Rejected')],
        required=False
    )