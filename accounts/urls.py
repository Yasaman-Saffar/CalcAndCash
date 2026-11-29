from django.urls import path, re_path
from . import views

urlpatterns = [
    path("signup/", views.PlayerSignupView.as_view(), name="account_signup"),
    path("staff-signup/", views.StaffSignupView.as_view(), name="account_staff_signup"),
    path('profile/', views.CompleteInformation.as_view(), name="profile"),
    
    # These paths precede the built-in allauth routes.
    re_path(
        r"^(?:phone/(?:verify|cancel-verify|change)|login/code(?:/confirm|/cancel)?)/$",
        views.retired_sms_view,
        name="account_retired_sms",
    ),
]
