from django.shortcuts import render

def submit_index(request):
    """
        Page for submitting address,
        and ultimately calculating how much money to save on residences.
    """
    return render(request, 'ep_bbr/submit_index.html')