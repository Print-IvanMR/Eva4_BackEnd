from django.db import models
from django.contrib.auth.models import User

class Categoria(models.Model):
    nombre = models.CharField(max_length=100)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return self.nombre

class Etiqueta(models.Model):
    nombre = models.CharField(max_length=50)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Evento(models.Model):
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField()
    lugar = models.CharField(max_length=150)

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='eventos'
    )

    etiquetas = models.ManyToManyField(
        Etiqueta,
        blank=True,
        related_name='eventos'
    )

    organizador = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='eventos'
    )

    def __str__(self):
        return self.titulo