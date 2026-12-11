from django.conf import settings


class PoliticaDeSegurancaMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.politica = '; '.join(
            f"{diretiva} {' '.join(fontes)}" for diretiva, fontes in settings.POLITICA_DE_SEGURANCA.items()
        )

    def __call__(self, request):
        resposta = self.get_response(request)
        resposta.setdefault('Content-Security-Policy', self.politica)
        return resposta
