"""
订单应用程序模型
电脑商城 - 订单管理模块模型
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from products.models import Product


class Order(models.Model):
    """订单模型"""
    STATUS_CHOICES = [
        ('pending', '待付款'),
        ('paid', '已付款'),
        ('shipped', '已发货'),
        ('delivered', '已送达'),
        ('cancelled', '已取消'),
        ('refunded', '已退款'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('alipay', '支付宝'),
        ('wechat', '微信支付'),
        ('bank_card', '银行卡'),
        ('cash_on_delivery', '货到付款'),
    ]

    # 基本信息
    order_number = models.CharField(max_length=20, unique=True, verbose_name='订单号')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='订单状态')
    
    # 金额信息
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='订单总金额')
    shipping_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0, verbose_name='运费')
    discount_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0, verbose_name='优惠金额')
    final_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='实付金额')
    
    # 收货信息
    shipping_name = models.CharField(max_length=50, verbose_name='收货人姓名')
    shipping_phone = models.CharField(max_length=11, verbose_name='收货人电话')
    shipping_address = models.TextField(verbose_name='收货地址')
    shipping_zip_code = models.CharField(max_length=10, blank=True, verbose_name='邮政编码')
    
    # 支付信息
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, blank=True, verbose_name='支付方式')
    payment_time = models.DateTimeField(blank=True, null=True, verbose_name='支付时间')
    payment_transaction_id = models.CharField(max_length=100, blank=True, verbose_name='支付交易号')
    
    # 物流信息
    shipping_company = models.CharField(max_length=50, blank=True, verbose_name='物流公司')
    tracking_number = models.CharField(max_length=50, blank=True, verbose_name='物流单号')
    shipped_time = models.DateTimeField(blank=True, null=True, verbose_name='发货时间')
    delivered_time = models.DateTimeField(blank=True, null=True, verbose_name='送达时间')
    
    # 备注信息
    notes = models.TextField(blank=True, verbose_name='订单备注')
    admin_notes = models.TextField(blank=True, verbose_name='管理员备注')
    
    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '订单'
        verbose_name_plural = '订单'
        ordering = ['-created_at']

    def __str__(self):
        return f"订单 {self.order_number}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            # 生成订单号
            import time
            self.order_number = f"ORD{int(time.time())}{self.user.id:04d}"
        super().save(*args, **kwargs)

    def get_status_display_cn(self):
        """获取中文状态显示"""
        status_dict = dict(self.STATUS_CHOICES)
        return status_dict.get(self.status, self.status)

    def can_cancel(self):
        """检查订单是否可以取消"""
        return self.status in ['pending', 'paid']

    def can_pay(self):
        """检查订单是否可以支付"""
        return self.status == 'pending'


class OrderItem(models.Model):
    """订单项模型"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='订单')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='产品')
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)], verbose_name='数量')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='单价')
    total_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='小计')

    class Meta:
        verbose_name = '订单项'
        verbose_name_plural = '订单项'

    def __str__(self):
        return f"{self.order.order_number} - {self.product.name}"

    def save(self, *args, **kwargs):
        self.total_price = self.quantity * self.price
        super().save(*args, **kwargs)


class OrderStatusLog(models.Model):
    """订单状态变更记录模型"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_logs', verbose_name='订单')
    old_status = models.CharField(max_length=20, verbose_name='原状态')
    new_status = models.CharField(max_length=20, verbose_name='新状态')
    operator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='操作人')
    notes = models.TextField(blank=True, verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '订单状态记录'
        verbose_name_plural = '订单状态记录'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.order.order_number} - {self.old_status} -> {self.new_status}"


class Refund(models.Model):
    """退款模型"""
    REFUND_STATUS_CHOICES = [
        ('pending', '待审核'),
        ('approved', '已同意'),
        ('rejected', '已拒绝'),
        ('completed', '已完成'),
    ]

    REFUND_TYPE_CHOICES = [
        ('full', '全额退款'),
        ('partial', '部分退款'),
    ]

    order = models.ForeignKey(Order, on_delete=models.CASCADE, verbose_name='订单')
    refund_number = models.CharField(max_length=20, unique=True, verbose_name='退款单号')
    refund_type = models.CharField(max_length=10, choices=REFUND_TYPE_CHOICES, verbose_name='退款类型')
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='退款金额')
    reason = models.TextField(verbose_name='退款原因')
    status = models.CharField(max_length=20, choices=REFUND_STATUS_CHOICES, default='pending', verbose_name='退款状态')
    
    # 处理信息
    processor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='处理人')
    process_notes = models.TextField(blank=True, verbose_name='处理备注')
    processed_at = models.DateTimeField(blank=True, null=True, verbose_name='处理时间')
    
    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='申请时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '退款申请'
        verbose_name_plural = '退款申请'
        ordering = ['-created_at']

    def __str__(self):
        return f"退款 {self.refund_number}"

    def save(self, *args, **kwargs):
        if not self.refund_number:
            # 生成退款单号
            import time
            self.refund_number = f"REF{int(time.time())}{self.order.id:04d}"
        super().save(*args, **kwargs)
