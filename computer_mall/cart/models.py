"""
购物车应用程序模型
电脑商城 - 购物车模块模型
"""
from django.db import models
from django.contrib.auth.models import User
from products.models import Product


class Cart(models.Model):
    """购物车模型"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='用户')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '购物车'
        verbose_name_plural = '购物车'

    def __str__(self):
        return f"{self.user.username} 的购物车"

    def get_total_items(self):
        """获取购物车商品总数量"""
        return sum(item.quantity for item in self.items.all())

    def get_total(self):
        """获取购物车总金额"""
        return sum(item.get_total() for item in self.items.all())

    def clear(self):
        """清空购物车"""
        self.items.all().delete()

    def add_item(self, product, quantity=1):
        """添加商品到购物车"""
        cart_item, created = self.items.get_or_create(
            product=product,
            defaults={'quantity': quantity}
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        return cart_item

    def remove_item(self, product):
        """从购物车移除商品"""
        try:
            cart_item = self.items.get(product=product)
            cart_item.delete()
            return True
        except CartItem.DoesNotExist:
            return False

    def update_item_quantity(self, product, quantity):
        """更新商品数量"""
        try:
            cart_item = self.items.get(product=product)
            if quantity <= 0:
                cart_item.delete()
            else:
                cart_item.quantity = quantity
                cart_item.save()
            return True
        except CartItem.DoesNotExist:
            return False


class CartItem(models.Model):
    """购物车项模型"""
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items', verbose_name='购物车')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='产品')
    quantity = models.PositiveIntegerField(default=1, verbose_name='数量')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='添加时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '购物车项'
        verbose_name_plural = '购物车项'
        unique_together = ['cart', 'product']

    def __str__(self):
        return f"{self.cart.user.username} - {self.product.name} x{self.quantity}"

    def get_total(self):
        """获取该项总金额"""
        return self.quantity * self.product.price

    def save(self, *args, **kwargs):
        # 检查库存
        if self.quantity > self.product.stock:
            raise ValueError(f"库存不足，当前库存：{self.product.stock}")
        super().save(*args, **kwargs)
