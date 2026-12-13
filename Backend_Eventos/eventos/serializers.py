from rest_framework import serializers
from .models import Categoria, Etiqueta, Evento
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError

class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nombre']


class EtiquetaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Etiqueta
        fields = ['id', 'nombre']


class EventoSerializer(serializers.ModelSerializer):
    categoria_detalle = CategoriaSerializer(
        source='categoria',
        read_only=True
    )

    etiquetas = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Etiqueta.objects.all(),
        required=False
    )

    etiquetas_detalle = serializers.SerializerMethodField()

    organizador = serializers.CharField(
        source='organizador.username',
        read_only=True
    )

    titulo = serializers.CharField(
        min_length=3,
        max_length=200
    )

    descripcion = serializers.CharField(
        min_length=10
    )

    lugar = serializers.CharField(
        min_length=1,
        max_length=150
    )

    class Meta:
        model = Evento
        fields = [
            'id',
            'titulo',
            'descripcion',
            'lugar',
            'categoria',
            'categoria_detalle',
            'etiquetas',
            'etiquetas_detalle',
            'organizador',
        ]

    def get_etiquetas_detalle(self, obj):
        return EtiquetaSerializer(
            obj.etiquetas.all(),
            many=True
        ).data

    def create(self, validated_data):
        etiquetas = validated_data.pop('etiquetas', [])
        evento = Evento.objects.create(**validated_data)
        evento.etiquetas.set(etiquetas)
        return evento

    def update(self, instance, validated_data):
        etiquetas = validated_data.pop('etiquetas', None)

        for campo, valor in validated_data.items():
            setattr(instance, campo, valor)

        instance.save()

        if etiquetas is not None:
            instance.etiquetas.set(etiquetas)

        return instance

class RegistroSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)
    email = serializers.EmailField(required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'password2']

    def validate(self, datos):
        if datos['password'] != datos['password2']:
            raise serializers.ValidationError({
                'password2': ['Las contraseñas no coinciden.']
            })

        try:
            validate_password(datos['password'])
        except DjangoValidationError as error:
            raise serializers.ValidationError({
                'password': error.messages
            })

        return datos

    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')

        usuario = User.objects.create_user(
            password=password,
            **validated_data
        )

        return usuario