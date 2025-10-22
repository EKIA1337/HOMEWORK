"""
购物车应用程序URL配置
电脑商城 - 购物车模块
"""
from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    # 购物车页面
    path('', views.cart_view, name='cart_view'),
    
    # 添加商品到购物车
    path('add/<int:product_id>/', views.cart_add, name='cart_add'),
    
    # 从购物车移除商品
    path('remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    
    # 更新购物车商品数量
    path('update/<int:product_id>/', views.cart_update, name='cart_update'),
    
    # 清空购物车
    path('clear/', views.cart_clear, name='cart_clear'),
    
    # 购物车商品数量
    path('count/', views.cart_count, name='cart_count'),
]
