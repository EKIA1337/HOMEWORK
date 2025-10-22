"""
用户应用程序模型
电脑商城 - 用户管理模块模型
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator


class UserProfile(models.Model):
    """用户扩展信息模型"""
    GENDER_CHOICES = [
        ('M', '男'),
        ('F', '女'),
        ('O', '其他'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='用户')
    avatar = models.ImageField(upload_to='avatars/', blank=True, verbose_name='头像')
    phone = models.CharField(
        max_length=11,
        validators=[RegexValidator(r'^1[3-9]\d{9}$', '请输入正确的手机号码')],
        blank=True,
        verbose_name='手机号码'
    )
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, verbose_name='性别')
    birth_date = models.DateField(blank=True, null=True, verbose_name='出生日期')
    bio = models.TextField(max_length=500, blank=True, verbose_name='个人简介')
    
    # 积分和等级
    points = models.PositiveIntegerField(default=0, verbose_name='积分')
    level = models.PositiveIntegerField(default=1, verbose_name='会员等级')
    
    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '用户资料'
        verbose_name_plural = '用户资料'

    def __str__(self):
        return f"{self.user.username} 的资料"

    def get_level_name(self):
        """获取会员等级名称"""
        level_names = {
            1: '普通会员',
            2: '银牌会员',
            3: '金牌会员',
            4: '钻石会员',
            5: 'VIP会员',
        }
        return level_names.get(self.level, '普通会员')


class Address(models.Model):
    """收货地址模型"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    name = models.CharField(max_length=50, verbose_name='收货人姓名')
    phone = models.CharField(
        max_length=11,
        validators=[RegexValidator(r'^1[3-9]\d{9}$', '请输入正确的手机号码')],
        verbose_name='联系电话'
    )
    province = models.CharField(max_length=20, verbose_name='省份')
    city = models.CharField(max_length=20, verbose_name='城市')
    district = models.CharField(max_length=20, verbose_name='区县')
    street = models.CharField(max_length=100, verbose_name='街道地址')
    zip_code = models.CharField(max_length=10, blank=True, verbose_name='邮政编码')
    is_default = models.BooleanField(default=False, verbose_name='是否默认地址')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '收货地址'
        verbose_name_plural = '收货地址'
        ordering = ['-is_default', '-created_at']

    def __str__(self):
        return f"{self.name} - {self.get_full_address()}"

    def get_full_address(self):
        """获取完整地址"""
        return f"{self.province}{self.city}{self.district}{self.street}"

    def save(self, *args, **kwargs):
        # 如果设置为默认地址，则取消其他默认地址
        if self.is_default:
            Address.objects.filter(user=self.user, is_default=True).update(is_default=False)
        super().save(*args, **kwargs)


class UserCoupon(models.Model):
    """用户优惠券模型"""
    COUPON_TYPE_CHOICES = [
        ('discount', '折扣券'),
        ('cash', '现金券'),
        ('free_shipping', '免运费券'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    coupon_code = models.CharField(max_length=20, verbose_name='优惠券代码')
    coupon_type = models.CharField(max_length=20, choices=COUPON_TYPE_CHOICES, verbose_name='优惠券类型')
    discount_value = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='优惠金额')
    min_order_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='最低订单金额')
    is_used = models.BooleanField(default=False, verbose_name='是否已使用')
    used_at = models.DateTimeField(blank=True, null=True, verbose_name='使用时间')
    expires_at = models.DateTimeField(verbose_name='过期时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '用户优惠券'
        verbose_name_plural = '用户优惠券'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.coupon_code}"

    def is_expired(self):
        """检查优惠券是否过期"""
        from django.utils import timezone
        return timezone.now() > self.expires_at


class UserPointsLog(models.Model):
    """用户积分记录模型"""
    POINT_TYPE_CHOICES = [
        ('earn', '获得'),
        ('spend', '消费'),
        ('expire', '过期'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    point_type = models.CharField(max_length=10, choices=POINT_TYPE_CHOICES, verbose_name='积分类型')
    points = models.IntegerField(verbose_name='积分数量')
    description = models.CharField(max_length=200, verbose_name='描述')
    order = models.ForeignKey('orders.Order', on_delete=models.SET_NULL, blank=True, null=True, verbose_name='关联订单')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '积分记录'
        verbose_name_plural = '积分记录'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.point_type} - {self.points}积分"
