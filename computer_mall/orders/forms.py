"""
订单应用程序表单
电脑商城 - 订单管理模块表单
"""
from django import forms
from .models import Order


class OrderForm(forms.ModelForm):
    """订单表单"""
    class Meta:
        model = Order
        fields = [
            'shipping_name', 'shipping_phone', 'shipping_address', 
            'shipping_zip_code', 'notes'
        ]
        widgets = {
            'shipping_address': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['shipping_name'].label = '收货人姓名'
        self.fields['shipping_phone'].label = '收货人电话'
        self.fields['shipping_address'].label = '收货地址'
        self.fields['shipping_zip_code'].label = '邮政编码'
        self.fields['notes'].label = '订单备注'
