"""
产品应用程序视图
电脑商城 - 产品管理模块视图
"""
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Product, Category, ProductReview


def product_list(request):
    """
    产品列表页面
    地址: /products/
    描述: 显示所有产品，支持分页和筛选
    """
    products = Product.objects.filter(is_active=True)
    
    # 分类筛选
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    # 价格筛选
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
    
    # 排序
    sort_by = request.GET.get('sort', 'name')
    if sort_by == 'price_asc':
        products = products.order_by('price')
    elif sort_by == 'price_desc':
        products = products.order_by('-price')
    elif sort_by == 'rating':
        products = products.order_by('-average_rating')
    else:
        products = products.order_by('name')
    
    # 分页
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    categories = Category.objects.all()
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'current_category': category_id,
        'sort_by': sort_by,
    }
    return render(request, 'products/product_list.html', context)


def product_detail(request, product_id):
    """
    产品详情页面
    地址: /products/<product_id>/
    描述: 显示单个产品的详细信息
    """
    product = get_object_or_404(Product, id=product_id, is_active=True)
    reviews = ProductReview.objects.filter(product=product).order_by('-created_at')[:5]
    related_products = Product.objects.filter(
        category=product.category,
        is_active=True
    ).exclude(id=product_id)[:4]
    
    context = {
        'product': product,
        'reviews': reviews,
        'related_products': related_products,
    }
    return render(request, 'products/product_detail.html', context)


def category_products(request, category_id):
    """
    产品分类页面
    地址: /products/category/<category_id>/
    描述: 显示特定分类下的所有产品
    """
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category, is_active=True)
    
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'category': category,
        'page_obj': page_obj,
    }
    return render(request, 'products/category_products.html', context)


def product_search(request):
    """
    产品搜索页面
    地址: /products/search/
    描述: 根据关键词搜索产品
    """
    query = request.GET.get('q', '')
    products = Product.objects.filter(is_active=True)
    
    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(brand__icontains=query)
        )
    
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'query': query,
        'page_obj': page_obj,
    }
    return render(request, 'products/product_search.html', context)


def product_compare(request):
    """
    产品比较页面
    地址: /products/compare/
    描述: 比较多个产品的规格和价格
    """
    product_ids = request.GET.getlist('products')
    products = Product.objects.filter(id__in=product_ids, is_active=True)
    
    context = {
        'products': products,
    }
    return render(request, 'products/product_compare.html', context)


def product_reviews(request, product_id):
    """
    产品评价页面
    地址: /products/<product_id>/reviews/
    描述: 显示产品的所有评价
    """
    product = get_object_or_404(Product, id=product_id, is_active=True)
    reviews = ProductReview.objects.filter(product=product).order_by('-created_at')
    
    paginator = Paginator(reviews, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'product': product,
        'page_obj': page_obj,
    }
    return render(request, 'products/product_reviews.html', context)
