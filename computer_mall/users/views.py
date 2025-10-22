"""
用户应用程序视图
电脑商城 - 用户管理模块视图
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import UserProfile, Address
from .forms import UserRegistrationForm, UserProfileForm, AddressForm


def user_register(request):
    """
    用户注册页面
    地址: /users/register/
    描述: 新用户注册表单
    """
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, '注册成功！欢迎来到电脑商城！')
            return redirect('users:user_profile')
    else:
        form = UserRegistrationForm()
    
    context = {'form': form}
    return render(request, 'users/register.html', context)


def user_login(request):
    """
    用户登录页面
    地址: /users/login/
    描述: 用户登录表单
    """
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, '登录成功！')
            return redirect('products:product_list')
        else:
            messages.error(request, '用户名或密码错误！')
    
    return render(request, 'users/login.html')


def user_logout(request):
    """
    用户登出
    地址: /users/logout/
    描述: 用户登出并重定向到首页
    """
    logout(request)
    messages.info(request, '您已成功登出！')
    return redirect('products:product_list')


@login_required
def user_profile(request):
    """
    用户个人中心
    地址: /users/profile/
    描述: 显示用户个人信息和统计
    """
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    addresses = Address.objects.filter(user=request.user)
    
    context = {
        'profile': profile,
        'addresses': addresses,
    }
    return render(request, 'users/profile.html', context)


@login_required
def edit_profile(request):
    """
    用户信息编辑
    地址: /users/profile/edit/
    描述: 编辑用户个人信息
    """
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, '个人信息更新成功！')
            return redirect('users:user_profile')
    else:
        form = UserProfileForm(instance=profile)
    
    context = {'form': form}
    return render(request, 'users/edit_profile.html', context)


@login_required
def address_list(request):
    """
    用户地址管理
    地址: /users/addresses/
    描述: 显示用户的所有收货地址
    """
    addresses = Address.objects.filter(user=request.user)
    context = {'addresses': addresses}
    return render(request, 'users/address_list.html', context)


@login_required
def address_add(request):
    """
    添加收货地址
    地址: /users/addresses/add/
    描述: 添加新的收货地址
    """
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            address.save()
            messages.success(request, '地址添加成功！')
            return redirect('users:address_list')
    else:
        form = AddressForm()
    
    context = {'form': form}
    return render(request, 'users/address_form.html', context)


@login_required
def address_edit(request, address_id):
    """
    编辑收货地址
    地址: /users/addresses/<address_id>/edit/
    描述: 编辑现有收货地址
    """
    address = get_object_or_404(Address, id=address_id, user=request.user)
    
    if request.method == 'POST':
        form = AddressForm(request.POST, instance=address)
        if form.is_valid():
            form.save()
            messages.success(request, '地址更新成功！')
            return redirect('users:address_list')
    else:
        form = AddressForm(instance=address)
    
    context = {'form': form, 'address': address}
    return render(request, 'users/address_form.html', context)


@login_required
def address_delete(request, address_id):
    """
    删除收货地址
    地址: /users/addresses/<address_id>/delete/
    描述: 删除收货地址
    """
    address = get_object_or_404(Address, id=address_id, user=request.user)
    
    if request.method == 'POST':
        address.delete()
        messages.success(request, '地址删除成功！')
        return redirect('users:address_list')
    
    context = {'address': address}
    return render(request, 'users/address_delete.html', context)


@login_required
def user_orders(request):
    """
    用户订单历史
    地址: /users/orders/
    描述: 显示用户的所有订单
    """
    from orders.models import Order
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    context = {'orders': orders}
    return render(request, 'users/user_orders.html', context)


@login_required
def user_favorites(request):
    """
    用户收藏
    地址: /users/favorites/
    描述: 显示用户收藏的产品
    """
    from products.models import Product
    favorites = Product.objects.filter(favorites__user=request.user)
    
    context = {'favorites': favorites}
    return render(request, 'users/user_favorites.html', context)
