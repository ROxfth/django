from django.core.files.storage import FileSystemStorage
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from .forms import UserBioForm


def process_get_view(request: HttpRequest) -> HttpResponse:
    """Отрисовка шаблона request-query-params.html"""
    a = request.GET.get('a', '')
    b = request.GET.get('b', '')
    result = a + b
    context = {
        'a': a,
        'b': b,
        'result': result,
    }
    return render(request, 'requestdataapp/request-query-params.html', context=context)


def user_form(request: HttpRequest) -> HttpResponse:
    """Отрисовка шаблона user-bio-form.html, через клас UserBioForm"""
    form = UserBioForm()
    context = {
        'form': form,
    }
    return render(request, 'requestdataapp/user-bio-form.html', context=context)


def handle_file_upload(request: HttpRequest) -> HttpResponse:
    """Отрисовка шаблона file-upload.html с ограничением размера файла в 1 МБ"""
    context: dict = {}
    if request.method == 'POST' and request.FILES.get('myfile'):
        my_file = request.FILES['myfile']
        max_size = 1_048_576  # 1 МБ в байтах
        if my_file.size > max_size:
            context['error'] = 'Превышен лимит загружаемого файла в 1 МБ.'
        else:
            fs = FileSystemStorage()
            filename = fs.save(my_file.name, my_file)
            context['success'] = f'Файл "{filename}" успешно загружен.'

    return render(request, 'requestdataapp/file-upload.html', context=context)
