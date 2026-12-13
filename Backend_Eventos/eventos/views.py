from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.db.models import Q
from rest_framework.pagination import PageNumberPagination
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .serializers import RegistroSerializer

from .models import Categoria, Etiqueta, Evento
from .serializers import (
    CategoriaSerializer,
    EtiquetaSerializer,
    EventoSerializer
)
from .permissions import EsOrganizadorOEsLectura

class CategoriaListaCrearView(generics.ListCreateAPIView):
    queryset = Categoria.objects.all().order_by('nombre')
    serializer_class = CategoriaSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated()]
        return [AllowAny()]

class CategoriaDetalleView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [IsAuthenticated()]
        return [AllowAny()]

    def perform_destroy(self, instance):
        if instance.eventos.exists():
            from rest_framework.exceptions import APIException

            error = APIException(
                'no se puede eliminar una categoria con eventos asociados'
            )
            error.status_code = 409
            raise error

        instance.delete()


class EtiquetaListaCrearView(generics.ListCreateAPIView):
    queryset = Etiqueta.objects.all().order_by('nombre')
    serializer_class = EtiquetaSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated()]
        return [AllowAny()]

class EventoPaginacion(PageNumberPagination):
    page_size = 6
    page_size_query_param = 'page_size'
    max_page_size = 50

class EventoListaCrearView(generics.ListCreateAPIView):
    serializer_class = EventoSerializer
    pagination_class = EventoPaginacion

    def get_queryset(self):
        queryset = Evento.objects.select_related(
            'categoria',
            'organizador'
        ).prefetch_related('etiquetas').all()

        busqueda = self.request.query_params.get('search')
        if busqueda:
            queryset = queryset.filter(
                Q(titulo__icontains=busqueda) |
                Q(descripcion__icontains=busqueda) |
                Q(lugar__icontains=busqueda)
            )

        categoria = self.request.query_params.get('categoria')
        if categoria and categoria.isdigit():
            queryset = queryset.filter(categoria_id=categoria)

        mios = self.request.query_params.get('mios')
        if mios == '1' and self.request.user.is_authenticated:
            queryset = queryset.filter(organizador=self.request.user)

        orden = self.request.query_params.get('ordering', 'titulo')
        ordenes_validos = ['titulo', '-titulo', 'id', '-id']

        if orden in ordenes_validos:
            queryset = queryset.order_by(orden)
        else:
            queryset = queryset.order_by('titulo')

        return queryset

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated()]
        return [AllowAny()]

    def perform_create(self, serializer):
        serializer.save(organizador=self.request.user)


class EventoDetalleView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Evento.objects.select_related(
        'categoria',
        'organizador'
    ).prefetch_related('etiquetas')
    serializer_class = EventoSerializer

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [
                IsAuthenticated(),
                EsOrganizadorOEsLectura()
            ]

        return [AllowAny()]

class RegistroView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegistroSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        usuario = serializer.save()

        return Response({
            'id': usuario.id,
            'username': usuario.username,
            'email': usuario.email
        }, status=status.HTTP_201_CREATED)

class PerfilView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            'id': request.user.id,
            'username': request.user.username,
            'email': request.user.email
        })