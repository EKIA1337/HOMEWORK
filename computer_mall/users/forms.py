"""
用户应用程序表单
电脑商城 - 用户管理模块表单
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from .models import UserProfile, Address


class UserRegistrationForm(UserCreationForm):
    """用户注册表单"""
    email = forms.EmailField(required=True, label='邮箱')
    phone = forms.CharField(
        max_length=11,
        validators=[RegexValidator(r'^1[3-9]\d{9}$', '请输入正确的手机号码')],
        label='手机号码'
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'phone', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = '用户名'
        self.fields['password1'].label = '密码'
        self.fields['password2'].label = '确认密码'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # 创建用户资料
            UserProfile.objects.create(
                user=user,
                phone=self.cleaned_data['phone']
            )
        return user


class UserProfileForm(forms.ModelForm):
    """用户资料表单"""
    class Meta:
        model = UserProfile
        fields = ['avatar', 'phone', 'gender', 'birth_date', 'bio']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['phone'].label = '手机号码'
        self.fields['gender'].label = '性别'
        self.fields['birth_date'].label = '出生日期'
        self.fields['bio'].label = '个人简介'


class AddressForm(forms.ModelForm):
    """地址表单"""
    class Meta:
        model = Address
        fields = ['name', 'phone', 'province', 'city', 'district', 'street', 'zip_code', 'is_default']
        widgets = {
            'street': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].label = '收货人姓名'
        self.fields['phone'].label = '联系电话'
        self.fields['province'].label = '省份'
        self.fields['city'].label = '城市'
        self.fields['district'].label = '区县'
        self.fields['street'].label = '街道地址'
        self.fields['zip_code'].label = '邮政编码'
        self.fields['is_default'].label = '设为默认地址'
