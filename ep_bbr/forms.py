from django import forms

class AddressSubmitForm(forms.Form):
    """Form for submitting the home address for sending to API."""
    street_name = forms.CharField(max_length=100, required=True, 
        widget=forms.TextInput(attrs={
        'type': 'text',
        'id': 'streetname',
        'name': 'streetname',
        'placeholder': 'Vejnavn',
    }))
    street_number = forms.CharField(max_length=10, required=True, 
        widget=forms.TextInput(attrs={
        'type': 'number',
        'id': 'streetnum',
        'name': 'streetnum',
        'value': 'Vejnr',
        'placeholder': 'Vejnummer',
        'pattern': '[0-9_]'
    }))
    zip_code = forms.CharField(max_length=4, required=True, 
        widget=forms.TextInput(attrs={
        'type': 'number',
        'id': 'zipcode',
        'name': 'zipcode',
        'value': 'Post nr',
        'placeholder': 'Postnummer',
        'pattern': '[0-9_]'
    }))
