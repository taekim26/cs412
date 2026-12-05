# File: project/forms.py
# Author: Tae Yeung Kim (kimty@bu.edu), 12/05/2026
# Description: define the forms that we use for create/update/delete operations for project application

from django import forms
from .models import Paper, Keyword, Review

class CreatePaperForm(forms.ModelForm):
    '''A form to manually add a new Paper to the database'''

    class Meta:
        model = Paper 
        fields = ['title', 'authors', 'url', 'abstract']

class CreateKeywordForm(forms.ModelForm):
    '''A form to add a new Keyword to the database'''

    class Meta:
        model = Keyword
        fields = ['term']

class ReviewForm(forms.ModelForm):
    '''A form to create or update a Review for a Paper'''

    class Meta:
        model = Review 
        fields = ['rating', 'comment']
