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
from . import functions as func
from . import structures as struct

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
        if form.is_valid():
            request.session['as_form_streetname'] = form.cleaned_data['street_name']
            request.session['as_form_streetnumber'] = form.cleaned_data['street_number']
            request.session['as_form_zipcode'] = form.cleaned_data['zip_code']
            return HttpResponseRedirect(reverse('ep_bbr:result'))
    
    context = {'form': form}
    return render(request, 'ep_bbr/submit_index.html', context)


def result(request):
    """
        Calculating the result and displaying it at last.
        STEPS FOR CALCULATING RESULTS TO RETURN:
        DATA NEEDED:
        :Total area of lot:
        :Construction year of house/building on lot:
        :Reconstruction year (Will be used instead of construction year if done at least once):

        STEP 1:
        Retrieve the JSON data for the home address itself to find the title number (matrikelnummer)
        STEP 2:
        Find the registered area in the JSON data about the lot identified by the title number.
        STEP 3:
        Find the construction year of the house/building on the lot.
    """
    # Initiate main calculation functions.
    main_calc_functions = func.Calculations()

    # Retrieve JSON Data for Home Address through BBR API.
    # FORMAT FOR <ADGANGSADRESSER>: ROAD-NAME HOUSE-NUMBER, ZIP-CODE
    # Use request.session dictionary to retrieve all the information submitted from frontend.
    try:
        address_data = requests.get("https://dawa.aws.dk/adgangsadresser?q=" 
            + request.session.get('as_form_streetname', None).lower().title().strip()
            + " " + request.session.get('as_form_streetnumber', None) + ", "
            + request.session.get('as_form_zipcode', None)).json()[0]
    except IndexError:
        # Failure - incorrect address entered.
        request.session['failure_reason'] = struct.failure_reasons.incorrect_address
        return HttpResponseRedirect(reverse('ep_bbr:result_failed'))
    
    # Get the ID for later use when finding building data.
    address_id = address_data['id'] # The ID of the home address

    # Find the registered area.
    lot_data = requests.get(address_data['jordstykke']['href']).json()
    registered_area = lot_data['registreretareal']

    # Get data of the building on the lot.
    building_data = requests.get('https://dawa.aws.dk/bbrlight/bygninger?adgangsadresseid='
    + address_id).json()

    # Check if there has been a reconstruction of the house. (Ombygningsår)
    # If done, then use reconstruction instead of the construction year.
    reconstruction_year = building_data[0]['OMBYG_AAR']
    # Find the construction year. (Opførelsesåret)
    construction_year = building_data[0]['OPFOERELSE_AAR']

    if reconstruction_year > 2014 or construction_year > 2014:
        # Then return to fail page - The house is too new.
        request.session['failure_reason'] = struct.failure_reasons.house_too_new
        return HttpResponseRedirect(reverse('ep_bbr:result_failed'))

    # All data needed have been collected. Calculate final result.
    # Get the energy label of the house,
    # and get the minimum and maximum expenses per kilowatt per year used.
    if reconstruction_year != 0:
        energy_label = main_calc_functions.find_energy_label_of_building(reconstruction_year)
        minimum_expense, maximum_expense = main_calc_functions.calculate_expenses(registered_area, reconstruction_year)
    else:
        energy_label = main_calc_functions.find_energy_label_of_building(construction_year)
        minimum_expense, maximum_expense = main_calc_functions.calculate_expenses(registered_area, construction_year)
    
    gas_price = 7.5
    yearly_expenses_min = minimum_expense * gas_price / 11 / 0.9
    yearly_expenses_max = maximum_expense * gas_price / 11 / 0.9

    expenses_min_monthly = yearly_expenses_min / 12
    expenses_max_monthly = yearly_expenses_max / 12

    reachable_heat_expense = main_calc_functions.calculate_heat_expense(registered_area)

    # Calculate how much potential there is to save money.
    saving_potential_min_expense = (expenses_min_monthly \
        - reachable_heat_expense) / expenses_min_monthly
    saving_potential_max_expense = (expenses_max_monthly \
        - reachable_heat_expense) / expenses_max_monthly

    context = {'energy_label': energy_label,
        'yearly_expenses_min': yearly_expenses_min,
        'yearly_expenses_max': yearly_expenses_max,
        'saving_potential_min_expense': saving_potential_min_expense * 100, # Percent
        'saving_potential_max_expense': saving_potential_max_expense * 100} # Percent
    
    return render(request, 'ep_bbr/result.html', context)
 

def result_failed(request):
    """
        Result failed.
        Show reason for failure.
    """
    # Get reason from request.session dictionary.
    freason = request.session.get('failure_reason')

    context = {'freason': freason}
    return render(request, 'ep_bbr/result_failed.html', context)


def contact(request):
    """
        Contact us page with info.
    """
    return render(request, 'ep_bbr/contact.html')
