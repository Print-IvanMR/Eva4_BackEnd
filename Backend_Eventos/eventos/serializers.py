from rest_framework import serializers
from .models import Categoria, Etiqueta, Evento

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
