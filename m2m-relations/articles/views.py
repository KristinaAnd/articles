from django.shortcuts import render
from articles.models import Article


def articles_list(request):
    template = 'articles/news.html'
    
    # Получаем все статьи
    object_list = Article.objects.all().order_by('-published_at')
    
    context = {
        'object_list': object_list
    }

    return render(request, template, context)
