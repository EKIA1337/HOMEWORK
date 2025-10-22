"""
购物车应用程序视图
电脑商城 - 购物车模块视图
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from .utils import get_cart
from products.models import Product


def cart_view(request):
    """
    购物车页面
    地址: /cart/
    描述: 显示购物车中的所有商品
    """
    cart = get_cart(request)
    cart_items = cart.items.all()
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
    }
    return render(request, 'cart/cart.html', context)


def cart_add(request, product_id):
    """
    添加商品到购物车
    地址: /cart/add/<product_id>/
    描述: 将商品添加到购物车
    """
    product = get_object_or_404(Product, id=product_id, is_active=True)
    cart = get_cart(request)
    
    # 检查库存
    quantity = int(request.POST.get('quantity', 1))
    if quantity > product.stock:
        if request.headers.get('Content-Type') == 'application/json':
            return JsonResponse({'error': '库存不足'}, status=400)
        messages.error(request, '库存不足！')
        return redirect('products:product_detail', product_id=product_id)
    
    # 添加商品到购物车
    cart_item, created = cart.items.get_or_create(
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not created:
        cart_item.quantity += quantity
        cart_item.save()
    
    if request.headers.get('Content-Type') == 'application/json':
        return JsonResponse({
            'success': True,
            'message': '商品已添加到购物车',
            'cart_count': cart.get_total_items()
        })
    
    messages.success(request, f'{product.name} 已添加到购物车！')
    return redirect('cart:cart_view')


def cart_remove(request, product_id):
    """
    从购物车移除商品
    地址: /cart/remove/<product_id>/
    描述: 从购物车中移除指定商品
    """
    product = get_object_or_404(Product, id=product_id)
    cart = get_cart(request)
    
    try:
        cart_item = cart.items.get(product=product)
        cart_item.delete()
        
        if request.headers.get('Content-Type') == 'application/json':
            return JsonResponse({
                'success': True,
                'message': '商品已从购物车移除',
                'cart_count': cart.get_total_items(),
                'cart_total': cart.get_total()
            })
        
        messages.success(request, f'{product.name} 已从购物车移除！')
    except cart.items.model.DoesNotExist:
        if request.headers.get('Content-Type') == 'application/json':
            return JsonResponse({'error': '商品不在购物车中'}, status=400)
        messages.error(request, '商品不在购物车中！')
    
    return redirect('cart:cart_view')


def cart_update(request, product_id):
    """
    更新购物车商品数量
    地址: /cart/update/<product_id>/
    描述: 更新购物车中商品的数量
    """
    product = get_object_or_404(Product, id=product_id)
    cart = get_cart(request)
    
    try:
        cart_item = cart.items.get(product=product)
        quantity = int(request.POST.get('quantity', 1))
        
        if quantity <= 0:
            cart_item.delete()
            message = '商品已从购物车移除'
        elif quantity > product.stock:
            if request.headers.get('Content-Type') == 'application/json':
                return JsonResponse({'error': '库存不足'}, status=400)
            messages.error(request, '库存不足！')
            return redirect('cart:cart_view')
        else:
            cart_item.quantity = quantity
            cart_item.save()
            message = '商品数量已更新'
        
        if request.headers.get('Content-Type') == 'application/json':
            return JsonResponse({
                'success': True,
                'message': message,
                'cart_count': cart.get_total_items(),
                'cart_total': cart.get_total(),
                'item_total': cart_item.get_total() if quantity > 0 else 0
            })
        
        messages.success(request, message)
    except cart.items.model.DoesNotExist:
        if request.headers.get('Content-Type') == 'application/json':
            return JsonResponse({'error': '商品不在购物车中'}, status=400)
        messages.error(request, '商品不在购物车中！')
    
    return redirect('cart:cart_view')


def cart_clear(request):
    """
    清空购物车
    地址: /cart/clear/
    描述: 清空购物车中的所有商品
    """
    cart = get_cart(request)
    cart.items.all().delete()
    
    if request.headers.get('Content-Type') == 'application/json':
        return JsonResponse({
            'success': True,
            'message': '购物车已清空',
            'cart_count': 0,
            'cart_total': 0
        })
    
    messages.success(request, '购物车已清空！')
    return redirect('cart:cart_view')


def cart_count(request):
    """
    购物车商品数量
    地址: /cart/count/
    描述: 返回购物车中商品的总数量
    """
    cart = get_cart(request)
    count = cart.get_total_items()
    
    return JsonResponse({
        'count': count,
        'total': cart.get_total()
    })
