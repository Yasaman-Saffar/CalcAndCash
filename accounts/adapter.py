from allauth.account.adapter import DefaultAccountAdapter
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from .forms import CustomPhoneField

User = get_user_model()


class CustomDefaultAccountAdapter(DefaultAccountAdapter):
    
    def phone_form_field(self, **kwargs):
        return CustomPhoneField(**kwargs)
    
    def clean_phone(self, phone):
        """
        Validate phone uniqueness depending on the current allauth flow:
        login or signup.
        """
        if self.request and 'login' in self.request.path:
            user = self.get_user_by_phone(phone)
            if user:
                return phone
            else:
                raise ValidationError('The phone number is not registered.')
        if self.request and 'signup' in self.request.path:
            if User.objects.filter(phone=phone).exists():
                raise ValidationError('This phone number has already registered.')
            return phone
        
        return phone
        
    def set_phone(self, user, phone: str, verified: bool):
        user.phone = phone
        user.phone_verified = verified
        user.save()

    def get_phone(self, user):
        return user.phone, user.phone_verified

    def get_user_by_phone(self, phone: str):
        try:
            return User.objects.get(phone=phone)
        except User.DoesNotExist:
            return None
