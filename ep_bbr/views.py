"""
    BBR API USEFUL INFORMATION:

    (1) FINDING DATA ABOUT THE HOUSE ADDRESS:
    https://dawa.aws.dk/adgangsadresser?q=<INSERT-ADDRESS - FORMAT: ROAD-NAME HOUSE-NUMBER, ZIP-CODE>
    
    Through the above link all information about that residence can be found in JSON format.
    It is found out from the title number (matrikelnummer), which is identifying the residence as a whole.
    This id is 3 characters with only small characters and numbers.
    Additionally, there are links in the JSON that lead to various information related to the residence and the lot.

    (2) FINDING DATA ABOUT THE LOT
    Data about the lot can be found through the link found in "lot" (jordstykke).
    Here, as an example, it points to the lot identified with the title number:
    https://dawa.aws.dk/jordstykker/151155/<TITLE-NUMBER>

    This data in above link includes:
    - Exact coordinates of lot (bbox)
    - The council the lot is located in (kommune)
    - Registered area (registreretareal)
    - The method used to measure the area (arealberegningsmetode)
    - Road area (vejareal)
    - The method used to measure the road area (vejarealberegningsmetode)
    - Another link to a JSON about the region it's located in (region)
    - The parish in the town (sogn)
    - The jurisdiction in the town (retskreds)

    (3) FINDING DATA ABOUT THE HOUSE/BUILDING
    Data about the house/building on the specified lot identified by the title number (matrikelnummer)
    can be found by utilizing this link formula:
    https://dawa.aws.dk/bbrlight/bygninger?adgangsadresseid=<ADGANGSADRESSEID>
    where the <ADGANGSADRESSEID> is the id parameter in the JSON data about the house address found in DAWA's ADGANGSADRESSER (1).

    Relevant data in above link includes:
    - Building ID (Bygning_id)
    - Construction Year (OPFOERELSE_AAR)
    - (last) Reconstruction Year (If done at least once) (OMBYG_AAR)
    - Other probably important values (not shown here)
"""
import json
import requests

from django.shortcuts import render
from django.http import HttpResponseRedirect
from django.urls import reverse

from .forms import AddressSubmitForm

def submit_index(request):
    """
        Page for submitting address, then sending that to result view,
        which will calculate the final result and display it.
    """
    if request.method != 'POST':
        # New form.
        form = AddressSubmitForm()
    else:
        # POST Data submitted - Process data with API.
        form = AddressSubmitForm(data=request.POST)

        return HttpResponseRedirect(reverse('ep_bbr:result', args=[form]))
    
    context = {'form': form}
    return render(request, 'ep_bbr/submit_index.html')


def result(request, submitted_address):
    """
        Calculating the result and displaying it at last.
        STEPS FOR CALCULATING RESULTS TO RETURN:
        DATA NEEDED:
        :Total area of lot:
        :Construction year of house/building on lot:

        STEP 1:
        Retrieve the JSON data for the home address itself to find the title number (matrikelnummer)
        STEP 2:
        Find the registered area in the JSON data about the lot identified by the title number.
        STEP 3:
        Find the construction year of the house/building on the lot.
    """
    # Retrieve JSON Data for Home Address through BBR API.
    # FORMAT FOR <ADGANGSADRESSER>: ROAD-NAME HOUSE-NUMBER, ZIP-CODE
    address_data = requests.get("https://dawa.aws.dk/adgangsadresser?q=" 
        + submitted_address.cleaned_data['road-name'].lowercase().title().strip()
        + " " + submitted_address.cleaned_data['house-number'] + ", "
        + submitted_address.cleaned_data['zip-code']).json()[0]
    
    # Get the ID for later use when finding building data.
    address_id = address_data['id'] # The ID of the home address

    # Find the registered area.
    lot_data = requests.get(address_data['jordstykke']['href']).json()
    registered_area = lot_data['registreretareal']

    # Find the construction year.
    building_data = requests.get('https://dawa.aws.dk/bbrlight/bygninger?adgangsadresseid='
        + address_id)
    construction_year = building_data['OPFOERELSE_AAR']

    # All data needed have been collected. Calculate final result.
    # TODO

    context = {'registered_area': registered_area, 'construction_year': construction_year}
    return render(request, 'ep_bbr/result.html', context)
 