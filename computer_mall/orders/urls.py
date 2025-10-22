"""
订单应用程序URL配置
电脑商城 - 订单管理模块
"""
from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    # 订单确认页面
    path('checkout/', views.order_checkout, name='order_checkout'),
    
    # 订单创建
    path('create/', views.order_create, name='order_create'),
    
    # 订单详情页面
    path('<int:order_id>/', views.order_detail, name='order_detail'),
    
    # 订单列表页面
    path('list/', views.order_list, name='order_list'),
    
    # 订单支付页面
    path('<int:order_id>/payment/', views.order_payment, name='order_payment'),
    
    # 订单取消
    path('<int:order_id>/cancel/', views.order_cancel, name='order_cancel'),
    
    # 订单状态更新
    path('<int:order_id>/status/', views.order_status_update, name='order_status_update'),
    
    # 订单评价
    path('<int:order_id>/review/', views.order_review, name='order_review'),
]
