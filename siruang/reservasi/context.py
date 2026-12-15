from .views import is_pengelola


def peran(request):
    return {'pengelola': is_pengelola(request.user)}
