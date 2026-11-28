# File: project/models.py
# Author: Tae Yeung Kim (kimty@bu.edu), 11/28/2026
# Description: data model for project application

from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User 

# Create your models here.
class Paper(models.Model):
    '''Standalone catalog entry for a research paper (no FK)'''
    title = models.CharField(max_length=300)
    authors = models.TextField()
    abstract = models.TextField(blank=True)
    published_date = models.DateField(null=True, blank=True)
    arxiv_id = models.CharField(max_length=50, blank=True)
    url = models.URLField(blank=True)

    def __str__(self):
        '''return a string representation of this model instance'''
        return f'{self.title}'

    def get_absolute_url(self):
        '''return the URL to display one instance of this model'''
        return reverse('project_paper_detail', kwargs={'pk': self.pk})

class Keyword(models.Model):
    '''Customized research topic by a user'''
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    term = models.CharField(max_length=100)
    created_date = models.DateField(auto_now_add=True)

    def __str__(self):
        '''return a string representation of this model instance'''
        return f'{self.term} ({self.user.username})'

class SavedPaper(models.Model):
    '''Links a Paper to a Keyword valut and records the date it was recommended'''
    # Choices of how the paper was added: (val stored in DB, label shown in UI)
    SOURCE_CHOICES = [
        ('api', 'arXiv API'),
        ('manual', 'Manual'),
    ]

    keyword = models.ForeignKey(Keyword, on_delete=models.CASCADE)
    paper = models.ForeignKey(Paper, on_delete=models.CASCADE)
    added_by = models.CharField(max_length=10, choices = SOURCE_CHOICES)
    date_added = models.DateField(auto_now_add=True)
    recommended_on = models.DateField(null=True, blank=True)

    def __str__(self):
        '''return a string representation of this model instance'''
        return f'{self.paper.title} [{self.keyword.term}]'

class Review(models.Model):
    '''A user rating (1-5) and optional short comment for the Paper'''
    # Choices of ratings: (val stored in DB, label shown in UI)
    RATING_CHOICES = [
        (1, '1'),
        (2, '2'),
        (3, '3'),
        (4, '4'),
        (5, '5'),
    ]

    paper = models.ForeignKey(Paper, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=RATING_CHOICES)
    comment = models.TextField(max_length=500, blank=True)
    created_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        '''return a string representation of this model instance'''
        return f'{self.user.username} - {self.paper.title} ({self.rating} ★)'
