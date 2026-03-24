import base64
from django.core.files.base import ContentFile
from django.db.models import Q
from django.shortcuts import render, redirect
from .models import Asset
from .forms import AssetForm
from django.core.paginator import Paginator
from django.contrib import messages  # Импорт для уведомлений

def home(request):
    search_query = request.GET.get('q', '')
    ordering = request.GET.get('ordering', 'new')
    
    assets = Asset.objects.all()
    
    if search_query:
        assets = assets.filter(title__icontains=search_query)

    if ordering == 'old':
        assets = assets.order_by('created_at')
    elif ordering == 'name':
        assets = assets.order_by('title')
    else:
        assets = assets.order_by('-created_at')
 
    # --- ПАГИНАЦИЯ (ШАГ 1) ---
    paginator = Paginator(assets, 8)       
    page_number = request.GET.get('page')       
    page_obj = paginator.get_page(page_number)
    # -------------------------
    
    context_data = {
        'page_title': 'Главная галерея',
        'page_obj': page_obj,  # Передаем page_obj вместо assets
    }

    return render(request, 'gallery/index.html', context_data)

def about(request):
    return render(request, 'gallery/about.html')

def upload(request):
    if request.method == 'POST':
        form = AssetForm(request.POST, request.FILES)

        if form.is_valid():
            # 1. Создаем объект, но пока НЕ сохраняем
            new_asset = form.save(commit=False)

            # 2. Получаем Base64 картинку
            image_data = request.POST.get('image_data')

            if image_data:
                format, imgstr = image_data.split(';base64,')
                ext = format.split('/')[-1]

                data = base64.b64decode(imgstr)

                file_name = f"{new_asset.title}_thumb.{ext}"

                new_asset.image.save(
                    file_name,
                    ContentFile(data),
                    save=False
                )

            # 3. Финальное сохранение
            new_asset.save()

            # ================= ШАГ 5: ДОБАВЛЯЕМ УВЕДОМЛЕНИЕ =================
            messages.success(request, f'Модель "{new_asset.title}" успешно загружена!')
            # ================================================================

            return redirect('home')

    else:
        form = AssetForm()

    return render(request, 'gallery/upload.html', {'form': form})