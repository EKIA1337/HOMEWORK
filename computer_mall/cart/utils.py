"""
购物车工具函数
电脑商城 - 购物车模块工具函数
"""
from .models import Cart


def get_cart(request):
    """获取或创建用户购物车"""
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        return cart
    else:
        # 对于未登录用户，可以使用session存储购物车信息
        # 这里简化处理，返回None
        return None
