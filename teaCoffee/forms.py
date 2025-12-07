from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Users, Addresses

class RegisterUserForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "Введите имейл"}))

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={"class": "form-control", "placeholder": "Введите имя пользователя", "autocomplete": "username"}),
            'password1': forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Введите пароль"}),
            'password2': forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Повторите пароль"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].help_text = ''
        self.fields['password1'].help_text = ''
        self.fields['password2'].help_text = ''

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Пользователь с таким email уже существует.")
        return email

class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            "class": "form-control form-control-lg py-2",
            "placeholder": "Введите имя пользователя",
            "autocomplete": "username"}),
        )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "form-control form-control-lg py-2", 
            "placeholder": "Введите пароль",
            "autocomplete": "current-password"}),
    )

class EditUserProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-control'}), required=False, label="Имя")
    last_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-control'}), required=False, label="Фамилия")
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}), required=True, label="Имейл")

    class Meta:
        model = Users
        fields = ['phone', 'birthday', 'newsletter']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7 XXX XXX-XX-XX', 'id': 'phone-input'}),
            'birthday': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}, format='%Y-%m-%d'),
            'newsletter': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    def __init__(self, *args, **kwargs):
        self.auth_user = kwargs.pop('auth_user', None)
        super().__init__(*args, **kwargs)
        
        if self.auth_user:
            self.fields['first_name'].initial = self.auth_user.first_name
            self.fields['last_name'].initial = self.auth_user.last_name
            self.fields['email'].initial = self.auth_user.email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:
            cleaned = ''.join(c for c in phone if c.isdigit() or c == '+')

            if cleaned.startswith('+7'):
                cleaned = cleaned[2:]
            elif cleaned.startswith('7'):
                cleaned = cleaned[1:]
            elif cleaned.startswith('8'):
                cleaned = cleaned[1:]

            if len(cleaned) == 10 and cleaned.isdigit():
                return '+7' + cleaned
            elif len(cleaned) == 0:
                return ''
            else:
                raise forms.ValidationError('Введите ровно 10 цифр номера телефона после +7. Пример результата: +7 (916) 123-45-67')
        return phone

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            queryset = User.objects.filter(email=email)
            if self.auth_user and self.auth_user.pk:
                queryset = queryset.exclude(pk=self.auth_user.pk)
            if queryset.exists():
                raise forms.ValidationError('Пользователь с таким email уже существует.')        
        return email


class AddressForm(forms.ModelForm):
    class Meta:
        model = Addresses
        fields = ['city', 'street', 'house', 'building', 'entrance', 'floor', 'apartment', 'postindex', 'additionalinfo']
        widgets = {
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'street': forms.TextInput(attrs={'class': 'form-control'}),
            'house': forms.TextInput(attrs={'class': 'form-control'}),
            'building': forms.TextInput(attrs={'class': 'form-control'}),
            'entrance': forms.TextInput(attrs={'class': 'form-control'}),
            'floor': forms.TextInput(attrs={'class': 'form-control'}),
            'apartment': forms.TextInput(attrs={'class': 'form-control'}),
            'postindex': forms.TextInput(attrs={'class': 'form-control'}),
            'additionalinfo': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'city': 'Город',
            'street': 'Улица',
            'house': 'Дом',
            'building': 'Корпус',
            'entrance': 'Подъезд',
            'floor': 'Этаж',
            'apartment': 'Квартира',
            'postindex': 'Почтовый индекс',
            'additionalinfo': 'Дополнительная информация',
        }