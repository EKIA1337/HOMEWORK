"""
产品应用程序模型
电脑商城 - 产品管理模块模型
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Category(models.Model):
    """产品分类模型"""
    name = models.CharField(max_length=100, verbose_name='分类名称')
    slug = models.SlugField(unique=True, verbose_name='URL标识')
    description = models.TextField(blank=True, verbose_name='分类描述')
    image = models.ImageField(upload_to='categories/', blank=True, verbose_name='分类图片')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '产品分类'
        verbose_name_plural = '产品分类'
        ordering = ['name']

    def __str__(self):
        return self.name


class Brand(models.Model):
    """品牌模型"""
    name = models.CharField(max_length=100, verbose_name='品牌名称')
    slug = models.SlugField(unique=True, verbose_name='URL标识')
    logo = models.ImageField(upload_to='brands/', blank=True, verbose_name='品牌标志')
    description = models.TextField(blank=True, verbose_name='品牌描述')
    website = models.URLField(blank=True, verbose_name='官方网站')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '品牌'
        verbose_name_plural = '品牌'
        ordering = ['name']

    def __str__(self):
        return self.name


class Product(models.Model):
    """产品模型"""
    name = models.CharField(max_length=200, verbose_name='产品名称')
    slug = models.SlugField(unique=True, verbose_name='URL标识')
    description = models.TextField(verbose_name='产品描述')
    short_description = models.CharField(max_length=300, verbose_name='简短描述')
    
    # 分类和品牌
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name='产品分类')
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, verbose_name='品牌')
    
    # 价格和库存
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='价格')
    original_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name='原价')
    stock = models.PositiveIntegerField(default=0, verbose_name='库存数量')
    
    # 产品规格
    sku = models.CharField(max_length=50, unique=True, verbose_name='产品编号')
    weight = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True, verbose_name='重量(kg)')
    dimensions = models.CharField(max_length=100, blank=True, verbose_name='尺寸')
    
    # 图片和媒体
    main_image = models.ImageField(upload_to='products/', verbose_name='主图片')
    
    # 状态和评分
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    is_featured = models.BooleanField(default=False, verbose_name='是否推荐')
    average_rating = models.FloatField(default=0, verbose_name='平均评分')
    review_count = models.PositiveIntegerField(default=0, verbose_name='评价数量')
    
    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '产品'
        verbose_name_plural = '产品'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    @property
    def discount_percentage(self):
        """计算折扣百分比"""
        if self.original_price and self.original_price > self.price:
            return round((self.original_price - self.price) / self.original_price * 100, 1)
        return 0

    def update_rating(self):
        """更新产品评分"""
        reviews = self.reviews.all()
        if reviews.exists():
            self.average_rating = sum(review.rating for review in reviews) / reviews.count()
            self.review_count = reviews.count()
        else:
            self.average_rating = 0
            self.review_count = 0
        self.save()


class ProductImage(models.Model):
    """产品图片模型"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', verbose_name='产品')
    image = models.ImageField(upload_to='products/images/', verbose_name='图片')
    alt_text = models.CharField(max_length=200, blank=True, verbose_name='图片描述')
    is_main = models.BooleanField(default=False, verbose_name='是否为主图')
    order = models.PositiveIntegerField(default=0, verbose_name='排序')

    class Meta:
        verbose_name = '产品图片'
        verbose_name_plural = '产品图片'
        ordering = ['order']

    def __str__(self):
        return f"{self.product.name} - 图片 {self.order}"


class ProductSpecification(models.Model):
    """产品规格模型"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='specifications', verbose_name='产品')
    name = models.CharField(max_length=100, verbose_name='规格名称')
    value = models.CharField(max_length=200, verbose_name='规格值')
    order = models.PositiveIntegerField(default=0, verbose_name='排序')

    class Meta:
        verbose_name = '产品规格'
        verbose_name_plural = '产品规格'
        ordering = ['order']

    def __str__(self):
        return f"{self.product.name} - {self.name}: {self.value}"


class ProductReview(models.Model):
    """产品评价模型"""
    RATING_CHOICES = [
        (1, '1星'),
        (2, '2星'),
        (3, '3星'),
        (4, '4星'),
        (5, '5星'),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews', verbose_name='产品')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    rating = models.IntegerField(choices=RATING_CHOICES, verbose_name='评分')
    title = models.CharField(max_length=200, verbose_name='评价标题')
    comment = models.TextField(verbose_name='评价内容')
    is_verified = models.BooleanField(default=False, verbose_name='是否验证购买')
    helpful_count = models.PositiveIntegerField(default=0, verbose_name='有用数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '产品评价'
        verbose_name_plural = '产品评价'
        ordering = ['-created_at']
        unique_together = ['product', 'user']

    def __str__(self):
        return f"{self.product.name} - {self.user.username} - {self.rating}星"


class ProductFavorite(models.Model):
    """产品收藏模型"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='favorites', verbose_name='产品')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='收藏时间')

    class Meta:
        verbose_name = '产品收藏'
        verbose_name_plural = '产品收藏'
        unique_together = ['product', 'user']

    def __str__(self):
        return f"{self.user.username} 收藏了 {self.product.name}"
