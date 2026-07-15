from django.db import models
from django.core.exceptions import ValidationError


class Tag(models.Model):
    name = models.CharField(max_length=50, verbose_name='Название тега')
    
    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Article(models.Model):
    title = models.CharField(max_length=256, verbose_name='Название')
    text = models.TextField(verbose_name='Текст')
    published_at = models.DateTimeField(verbose_name='Дата публикации')
    image = models.ImageField(null=True, blank=True, verbose_name='Изображение')
    
    tags = models.ManyToManyField(
        Tag,
        through='Scope',
        through_fields=('article', 'tag'),
        related_name='articles',
        verbose_name='Теги'
    )
    
    class Meta:
        verbose_name = 'Статья'
        verbose_name_plural = 'Статьи'
        ordering = ['-published_at']
    
    def __str__(self):
        return self.title
    
    def get_main_tag(self):
        main_scope = self.scopes.filter(is_main=True).first()
        return main_scope.tag if main_scope else None


class Scope(models.Model):
    article = models.ForeignKey(
        Article, 
        on_delete=models.CASCADE, 
        related_name='scopes'
    )
    tag = models.ForeignKey(
        Tag, 
        on_delete=models.CASCADE, 
        related_name='scopes'
    )
    is_main = models.BooleanField(default=False, verbose_name='Основной тег')
    
    class Meta:
        verbose_name = 'Тематика статьи'
        verbose_name_plural = 'Тематики статьи'
        ordering = ['-is_main', 'tag__name']
        unique_together = [['article', 'tag']]
    
    def __str__(self):
        return f"{self.article.title} - {self.tag.name}"
    
    def clean(self):
        # Проверяем, что статья сохранена перед валидацией
        if self.article_id is None:
            # Статья еще не сохранена, пропускаем валидацию
            return
        
        if self.is_main:
            # Проверяем, есть ли уже основной тег у этой статьи
            existing_main = Scope.objects.filter(
                article=self.article,
                is_main=True
            ).exclude(pk=self.pk).exists()
            
            if existing_main:
                raise ValidationError('У статьи может быть только один основной тег')
