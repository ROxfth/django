from django.core.files.storage import FileSystemStorage
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from .forms import UserBioForm, UploadFileForm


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
    """Отрисовка шаблона file-upload.html"""
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            my_file = form.cleaned_data['file']
            fs = FileSystemStorage()
            filename = fs.save(my_file.name, my_file)
            print('saved file', filename)

    else:
        form = UploadFileForm()

    context = {
        'form': form
    }

    return render(request, 'requestdataapp/file-upload.html', context=context)
