from time import time

from django.http import HttpRequest, HttpResponse


def set_useragent_on_request_middleware(get_response):
    """
    Функция читает из запроса USER_AGENT и устанавливает его в качестве отдельного поля на объект Request
    """
    print('Старт приложения')

    def middleware(request: HttpRequest):
        print('до ответа')
        request.user_agent = request.META.get('HTTP_USER_AGENT', 'unknown')
        response = get_response(request)
        print('после ответа')
        return response

    return middleware


class CountRequestsMiddleware:
    """Хранит на себе настройки и может изменяться(можно сделать подсчет страниц)"""
    def __init__(self, get_response):
        self.get_response = get_response
        self.requests_count = 0
        self.responses_count = 0
        self.exceptions_count = 0

    def __call__(self, request: HttpRequest):
        """Что будет вызвано при обработке запроса"""
        self.requests_count += 1
        print('requests count', self.requests_count)
        response = self.get_response(request)
        self.responses_count += 1
        print('responses count', self.responses_count)
        return response

    def process_exception(self, request: HttpRequest, exception: Exception):
        """Обработка и подсчет ошибок"""
        self.exceptions_count += 1
        print(f'Получено {self.exceptions_count} исключений.')


class ThrottleRequestsMiddleware:
    """Ограничивает частоту запросов на основе IP-адреса"""
    def __init__(self, get_response):
        self.get_response = get_response
        self.ip_requests = {}  # хранит время последнего запроса для каждого IP
        self.rate_limit = 0.0000001  # 1 секунда между запросами
        self.excluded_paths = ['/req/upload/']  # Пути, исключённые из троттлинга

    def __call__(self, request: HttpRequest):
        if request.path in self.excluded_paths:
            return self.get_response(request)

        ip_address = request.META.get('REMOTE_ADDR', 'unknown')
        current_time = time()

        # Проверяем, когда был последний запрос от этого IP
        last_request_time = self.ip_requests.get(ip_address, 0)
        if current_time - last_request_time < self.rate_limit:
            return HttpResponse(
                'Слишком много запросов. Попробуйте ещё раз позже.',
                status=429
            )

        # Обновляем время последнего запроса
        self.ip_requests[ip_address] = current_time
        response = self.get_response(request)
        return response
