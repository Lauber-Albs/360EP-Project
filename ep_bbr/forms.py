from django import forms

class AddressSubmitForm(forms.Form):
    """Form for submitting the home address for sending to API."""
    road_name = forms.CharField(max_length=100)
    house_number = forms.IntegerField()
    zip_code = forms.IntegerField()
