from django.db import models


class SystemMaster(models.Model):
    name = models.CharField(max_length=250,unique=True)
    value = models.TextField(max_length=250)
    image = models.FileField(upload_to='master/',blank=True,null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name