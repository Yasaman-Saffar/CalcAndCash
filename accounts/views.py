
from django.views.generic import UpdateView
from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404
from django.http import Http404
from allauth.account.views import SignupView

from .models import Profile

class StaffSignupView(SignupView):
    template_name = "account/signup.html"

    def dispatch(self, request, *args, **kwargs):
        request.session["is_staff_signup"] = True
        return super().dispatch(request, *args, **kwargs)
    
class PlayerSignupView(SignupView):
    template_name = "account/signup.html"

    def dispatch(self, request, *args, **kwargs):
        request.session["is_staff_signup"] = False
        return super().dispatch(request, *args, **kwargs)
    
class CompleteInformation(UpdateView):
    model = Profile
    fields = [
        'profile_username', 
        'first_name', 
        'last_name', 
        'national_id', 
        'date_of_birth', 
        'gender', 
        'avatar'
    ]
    template_name = 'dashboard/update_information.html'
    success_url = reverse_lazy('dashboard')
    
    def get_object(self):
        return get_object_or_404(self.model, pk=self.request.user.profile.pk)


def retired_sms_view(request):
    raise Http404
