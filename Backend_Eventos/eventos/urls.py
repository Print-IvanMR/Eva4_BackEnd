from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import RegistroView, PerfilView
from .views import (
    CategoriaListaCrearView,
    CategoriaDetalleView,
    EtiquetaListaCrearView,
    EventoListaCrearView,
    EventoDetalleView,
)

urlpatterns = [
    path('categorias/', CategoriaListaCrearView.as_view()),
    path('categorias/<int:pk>/', CategoriaDetalleView.as_view()),
    path('etiquetas/', EtiquetaListaCrearView.as_view()),
    path('eventos/', EventoListaCrearView.as_view()),
    path('eventos/<int:pk>/', EventoDetalleView.as_view()),
    path('auth/register/', RegistroView.as_view()),
    path('auth/token/', TokenObtainPairView.as_view()),
    path('auth/token/refresh/', TokenRefreshView.as_view()),
    path('auth/profile/', PerfilView.as_view()),
]
