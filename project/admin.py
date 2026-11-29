# File: project/adminpy
# Author: Tae Yeung Kim (kimty@bu.edu), 11/29/2026
# Description: Register project models with the Django admin site

from django.contrib import admin
from .models import Paper, Keyword, SavedPaper, Review 

# Register your models here.
admin.site.register(Paper)
admin.site.register(Keyword)
admin.site.register(SavedPaper)
admin.site.register(Review)