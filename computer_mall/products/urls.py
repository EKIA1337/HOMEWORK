"""
产品应用程序URL配置
电脑商城 - 产品管理模块
"""
from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    # 产品列表页面
    path('', views.product_list, name='product_list'),
    
    # 产品详情页面
    path('<int:product_id>/', views.product_detail, name='product_detail'),
    
    # 产品分类页面
    path('category/<int:category_id>/', views.category_products, name='category_products'),
    
    # 产品搜索页面
    path('search/', views.product_search, name='product_search'),
    
    # 产品比较页面
    path('compare/', views.product_compare, name='product_compare'),
    
    # 产品评价页面
    path('<int:product_id>/reviews/', views.product_reviews, name='product_reviews'),
]
