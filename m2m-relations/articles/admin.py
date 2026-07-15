from django.contrib import admin
from django.forms import BaseInlineFormSet
from django.core.exceptions import ValidationError

from .models import Article, Tag, Scope


class ScopeInlineFormset(BaseInlineFormSet):
    def clean(self):
        super().clean()
        
        # Собираем все формы, которые не помечены на удаление
        forms = [form for form in self.forms if not form.cleaned_data.get('DELETE', False)]
        
        # Проверяем, что добавлен хотя бы один тег
        if not forms:
            raise ValidationError('Добавьте хотя бы один тег')
        
        # Проверяем, что есть ровно один основной тег
        main_count = 0
        for form in forms:
            if form.cleaned_data.get('is_main', False):
                main_count += 1
        
        if main_count == 0:
            raise ValidationError('Необходимо выбрать один основной тег')
        
        if main_count > 1:
            raise ValidationError('Может быть только один основной тег')
        
        # Проверяем, что нет дублирующихся тегов для одной статьи
        tag_ids = []
        for form in forms:
            tag = form.cleaned_data.get('tag')
            if tag:
                if tag.id in tag_ids:
                    raise ValidationError(f'Тег "{tag.name}" не может быть добавлен дважды')
                tag_ids.append(tag.id)


class ScopeInline(admin.TabularInline):
    model = Scope
    formset = ScopeInlineFormset
    extra = 1
    fields = ['tag', 'is_main']
    verbose_name = 'Тематика статьи'
    verbose_name_plural = 'Тематики статьи'


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'published_at', 'get_main_tag_display']
    list_filter = ['published_at']
    search_fields = ['title', 'text']
    inlines = [ScopeInline]
    
    def get_main_tag_display(self, obj):
        """Отображение основного тега в списке статей"""
        main_tag = obj.get_main_tag()
        return main_tag.name if main_tag else 'Не указан'
    get_main_tag_display.short_description = 'Основной тег'


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']
