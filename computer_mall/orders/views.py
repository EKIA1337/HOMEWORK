"""
订单应用程序视图
电脑商城 - 订单管理模块视图
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from .models import Order, OrderItem
from .forms import OrderForm
from cart.utils import get_cart


@login_required
def order_checkout(request):
    """
    订单确认页面
    地址: /orders/checkout/
    描述: 确认订单信息和收货地址
    """
    cart = get_cart(request)
    if not cart.items.exists():
        messages.warning(request, '购物车为空，无法下单！')
        return redirect('cart:cart_view')
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.total_amount = cart.get_total()
            order.save()
            
            # 创建订单项
            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )
            
            # 清空购物车
            cart.clear()
            
            messages.success(request, '订单创建成功！')
            return redirect('orders:order_detail', order_id=order.id)
    else:
        form = OrderForm()
    
    context = {
        'cart': cart,
        'form': form,
    }
    return render(request, 'orders/checkout.html', context)


@login_required
def order_create(request):
    """
    订单创建
    地址: /orders/create/
    描述: 创建新订单
    """
    cart = get_cart(request)
    if not cart.items.exists():
        return JsonResponse({'error': '购物车为空'}, status=400)
    
    # 创建订单
    order = Order.objects.create(
        user=request.user,
        total_amount=cart.get_total(),
        status='pending'
    )
    
    # 创建订单项
    for item in cart.items.all():
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )
    
    # 清空购物车
    cart.clear()
    
    return JsonResponse({
        'success': True,
        'order_id': order.id,
        'redirect_url': f'/orders/{order.id}/'
    })


@login_required
def order_detail(request, order_id):
    """
    订单详情页面
    地址: /orders/<order_id>/
    描述: 显示订单详细信息
    """
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order_items = order.items.all()
    
    context = {
        'order': order,
        'order_items': order_items,
    }
    return render(request, 'orders/order_detail.html', context)


@login_required
def order_list(request):
    """
    订单列表页面
    地址: /orders/list/
    描述: 显示用户的所有订单
    """
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    # 状态筛选
    status = request.GET.get('status')
    if status:
        orders = orders.filter(status=status)
    
    paginator = Paginator(orders, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'current_status': status,
    }
    return render(request, 'orders/order_list.html', context)


@login_required
def order_payment(request, order_id):
    """
    订单支付页面
    地址: /orders/<order_id>/payment/
    描述: 处理订单支付
    """
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    if order.status != 'pending':
        messages.error(request, '该订单无法支付！')
        return redirect('orders:order_detail', order_id=order_id)
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        
        # 模拟支付处理
        if payment_method:
            order.status = 'paid'
            order.payment_method = payment_method
            order.save()
            
            messages.success(request, '支付成功！')
            return redirect('orders:order_detail', order_id=order_id)
        else:
            messages.error(request, '请选择支付方式！')
    
    context = {'order': order}
    return render(request, 'orders/payment.html', context)


@login_required
def order_cancel(request, order_id):
    """
    订单取消
    地址: /orders/<order_id>/cancel/
    描述: 取消订单
    """
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    if order.status not in ['pending', 'paid']:
        messages.error(request, '该订单无法取消！')
        return redirect('orders:order_detail', order_id=order_id)
    
    if request.method == 'POST':
        order.status = 'cancelled'
        order.save()
        
        messages.success(request, '订单已取消！')
        return redirect('orders:order_detail', order_id=order_id)
    
    context = {'order': order}
    return render(request, 'orders/order_cancel.html', context)


@login_required
def order_status_update(request, order_id):
    """
    订单状态更新
    地址: /orders/<order_id>/status/
    描述: 更新订单状态（管理员功能）
    """
    order = get_object_or_404(Order, id=order_id)
    
    if not request.user.is_staff:
        messages.error(request, '权限不足！')
        return redirect('orders:order_detail', order_id=order_id)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['pending', 'paid', 'shipped', 'delivered', 'cancelled']:
            order.status = new_status
            order.save()
            messages.success(request, '订单状态更新成功！')
        
        return redirect('orders:order_detail', order_id=order_id)
    
    context = {'order': order}
    return render(request, 'orders/status_update.html', context)


@login_required
def order_review(request, order_id):
    """
    订单评价
    地址: /orders/<order_id>/review/
    描述: 对订单中的产品进行评价
    """
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    if order.status != 'delivered':
        messages.error(request, '只有已完成的订单才能评价！')
        return redirect('orders:order_detail', order_id=order_id)
    
    if request.method == 'POST':
        # 处理评价提交
        for item in order.items.all():
            rating = request.POST.get(f'rating_{item.id}')
            comment = request.POST.get(f'comment_{item.id}')
            
            if rating:
                from products.models import ProductReview
                ProductReview.objects.create(
                    product=item.product,
                    user=request.user,
                    rating=int(rating),
                    comment=comment
                )
        
        messages.success(request, '评价提交成功！')
        return redirect('orders:order_detail', order_id=order_id)
    
    context = {'order': order}
    return render(request, 'orders/order_review.html', context)
