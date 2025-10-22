"""
用户应用程序URL配置
电脑商城 - 用户管理模块
"""
from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    # 用户注册页面
    path('register/', views.user_register, name='user_register'),
    
    # 用户登录页面
    path('login/', views.user_login, name='user_login'),
    
    # 用户登出
    path('logout/', views.user_logout, name='user_logout'),
    
    # 用户个人中心
    path('profile/', views.user_profile, name='user_profile'),
    
    # 用户信息编辑
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    
    # 用户地址管理
    path('addresses/', views.address_list, name='address_list'),
    path('addresses/add/', views.address_add, name='address_add'),
    path('addresses/<int:address_id>/edit/', views.address_edit, name='address_edit'),
    path('addresses/<int:address_id>/delete/', views.address_delete, name='address_delete'),
    
    # 用户订单历史
    path('orders/', views.user_orders, name='user_orders'),
    
    # 用户收藏
    path('favorites/', views.user_favorites, name='user_favorites'),
]
