from django.contrib import admin
from . import models

# Register your models here.

admin.site.register(models.User)
admin.site.register(models.OTP_codes)
admin.site.register(models.Card)
admin.site.register(models.Payment)
