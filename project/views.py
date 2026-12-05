# File: project/views.py
# Author: Tae Yeung Kim (kimty@bu.edu), 12/03/2026
# Description: class-based views and function-based view for project application

from django.shortcuts import render
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse 
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import UserCreationForm 
from django.contrib.auth.models import User 
from django.contrib.auth import login 
from django.utils import timezone
from .models import Paper, Keyword, SavedPaper, Review
from .forms import CreatePaperForm, CreateKeywordForm, ReviewForm

import plotly 
import plotly.graph_objs as go 

# Class-Based View
class ProjectLoginRequiredMixin(LoginRequiredMixin):
    '''Subclass of LoginRequiredMixin for project views for logged in user'''
    def get_login_url(self):
        '''return the URL for the login page'''
        return reverse('project_login')

class DashboardListView(ProjectLoginRequiredMixin, ListView):
    '''Display the logged-in user's dashboard'''
    model = SavedPaper 
    template_name = 'project/dashboard.html'
    context_object_name = 'saved_papers'

    def get_queryset(self):
        '''return recommended SavedPapers for the logged-in user, filtered by GET params'''
        # For dashboard papers list (already recommended)
        queryset = SavedPaper.objects.filter(
            keyword__user=self.request.user,
            recommended_on__isnull=False).order_by('-recommended_on', '-id')

        # Filter by title search
        q = self.request.GET.get('q', '').strip()
        if q:
            queryset = queryset.filter(paper__title__icontains=q)

        # Filter by keyword
        keyword_id = self.request.GET.get('keyword', '')
        if keyword_id:
            queryset = queryset.filter(keyword__id=keyword_id)

        # Filter by review status (rated or unrated)
        status = self.request.GET.get('status', '')
        if status == 'rated':
            # values_list(... flat=True) extracts only the ... column not full model objects or tuples
            rated_paper_ids = Review.objects.filter(user=self.request.user).values_list('paper_id', flat=True)
            queryset = queryset.filter(paper_id__in=rated_paper_ids)
        elif status =='unrated':
            rated_paper_ids = Review.objects.filter(user=self.request.user).values_list('paper_id', flat=True)
            queryset = queryset.exclude(paper_id__in=rated_paper_ids)

        return queryset

    def get_context_data(self, **kwargs):
        '''add user reviews, summary statistics, filter options, and bar chart'''
        context = super().get_context_data(**kwargs)

        # Map each paper_id to the logged-in user's Review
        user_reviews = Review.objects.filter(user=self.request.user)
        review_by_paper = {r.paper_id: r for r in user_reviews}

        # Attach user_review directly to each SavedPaper
        saved_papers = list(context['saved_papers'])
        for sp in saved_papers:
            sp.user_review = review_by_paper.get(sp.paper_id)
        context['saved_papers'] = saved_papers

        # Summary statistics for top boxes
        all_recommended = SavedPaper.objects.filter(
            keyword__user=self.request.user,
            recommended_on__isnull=False
        )
        context['total_recommended'] = all_recommended.count()
        context['total_rated'] = user_reviews.count()
        context['total_comments'] = user_reviews.exclude(comment='').count()

        # Filter dropdown options and current values
        context['keywords'] = Keyword.objects.filter(user=self.request.user).order_by('term')
        context['q'] = self.request.GET.get('q', '')
        context['selected_keyword'] = self.request.GET.get('keyword', '')
        context['selected_status'] = self.request.GET.get('status', '')

        # Plotly bar chart
        rating_counts = {star: 0 for star in range(1, 6)}
        for r in user_reviews:
            rating_counts[r.rating] += 1

        x = [f'{star} ★' for star in range(1, 6)]
        y = [rating_counts[star] for star in range(1, 6)]
        fig = go.Bar(x=x, y=y)
        title_text = f'My Paper Ratings Distribution (n={user_reviews.count()})'
        graph_div_rating = plotly.offline.plot({
            'data': [fig],
            'layout_title_text': title_text,
        }, auto_open=False, output_type='div')
        context['graph_div_rating'] = graph_div_rating

        return context 

class PaperDetailView(ProjectLoginRequiredMixin, DetailView):
    '''Display a single paper and the logged-in user's review'''
    model = Paper 
    template_name = 'project/paper_detail.html'
    context_object_name = 'paper'

    def get_context_data(self, **kwargs):
        '''add saved_paper and review for the logged-in user'''
        context = super().get_context_data(**kwargs)
        context['saved_paper'] = SavedPaper.objects.filter(paper=self.object, keyword__user=self.request.user).first()
        context['review'] = Review.objects.filter(paper=self.object, user=self.request.user).first()

        return context

class CreatePaperView(ProjectLoginRequiredMixin, CreateView):
    '''Create a Paper and link it to one of the user's Keyword vaults'''
    form_class = CreatePaperForm
    template_name = 'project/create_paper_form.html'

    def get_context_data(self, **kwargs):
        '''pass the logged-in user's keywords for the vault dropdown'''
        context = super().get_context_data(**kwargs)
        context['keywords'] = Keyword.objects.filter(user=self.request.user).order_by('term')
        context['error'] = ''

        return context

    def form_valid(self, form):
        '''save the Paper and create a SavedPaper entry for the chosen Keyword'''
        keyword_id = self.request.POST.get('keyword')
        keyword = Keyword.objects.filter(pk=keyword_id, user=self.request.user).first()
        if keyword is None:
            context = self.get_context_data(form=form)
            context['error'] = 'Please select one of your keywords.'

            return render(self.request, self.template_name, context)

        response = super().form_valid(form)

        SavedPaper.objects.create(keyword=keyword, paper=self.object, added_by='manual')

        return response

class CreateKeywordView(ProjectLoginRequiredMixin, CreateView):
    '''Create a new Keyword for the logged-in user'''
    form_class = CreateKeywordForm
    template_name = 'project/create_keyword_form.html'

    def get_context_data(self, **kwargs):
        '''pass existing keywords and empty error message'''
        context = super().get_context_data(**kwargs)
        context['keywords'] = Keyword.objects.filter(user=self.request.user).order_by('term')
        context['error'] = ''
        
        return context

    def form_valid(self, form):
        '''attach logged-in user and prevent duplicate keywords'''
        term = form.cleaned_data['term'].strip()
        existing = Keyword.objects.filter(user=self.request.user, term__iexact=term).first()
        if existing is not None:
            context = self.get_context_data(form=form)
            context['error'] = f'You already have the keyword "{existing.term}".'

            return render(self.request, self.termplate_name, context)

        form.instance.user = self.request.user 
        form.instance.term = term 

        return super().form_valid(form)

    def get_success_url(self):
        '''return to the dashboard after adding a keyword'''
        return reverse('project_dashboard')

class CreateReviewView(ProjectLoginRequiredMixin, CreateView):
    '''Create a new Review for a specific Paper'''
    form_class = ReviewForm 
    template_name = 'project/create_review_form.html'

    def get_context_data(self, **kwargs):
        '''pass the Paper object and empty error message to the template'''
        context = super().get_context_data(**kwargs)
        paper = Paper.objects.get(pk=self.kwargs['pk'])
        context['paper'] = paper 
        context['error'] = ''

        return context 

    def form_valid(self, form):
        '''attach paper and user, and prevent duplicate reviews by the same user'''
        paper = Paper.objects.get(pk=self.kwargs['pk'])
        existing = Review.objects.filter(paper=paper, user=self.request.user).first()
        if existing is not None:
            context = self.get_context_data(form=form)
            context['error'] = 'You have already reviewed this paper.'

            return render(self.request, self.template_name, context)

        form.instance.paper = paper 
        form.instance.user = self.request.user 

        return super().form_valid(form)

    def get_success_url(self):
        '''return to the paper detail page after creating a review'''

        return reverse('project_paper_detail', kwargs={'pk': self.kwargs['pk']})

class UpdateReviewView(ProjectLoginRequiredMixin, UpdateView):
    '''Update an existing Review (owner only)'''
    model = Review 
    form_class = ReviewForm 
    template_name = 'project/update_review_form.html'
    context_object_name = 'review'

    def get_queryset(self):
        '''restrict editing to reviews owned by the logged-in user'''

        return Review.objects.filter(user=self.request.user)

    def get_success_url(self):
        '''return to the paper detail page after updating a review'''

        return reverse('project_paper_detail', kwargs={'pk': self.object.paper.pk})

class DeleteReviewView(ProjectLoginRequiredMixin, DeleteView):
    '''Delete an existing Review with a confirmation page (owner only)'''
    model = Review 
    template_name = 'project/delete_review_form.html'
    context_object_name = 'review'

    def get_queryset(self):
        '''restrict deletion to reviews owned by the logged-in user'''
        
        return Review.objects.filter(user=self.request.user)

    def get_success_url(self):
        '''return to the paper detail page after deleting a review'''
        
        return reverse('project_paper_detail', kwargs={'pk': self.object.paper.pk})

class RegisterView(CreateView):
    '''Create a new User account and login automatically'''
    model = User 
    form_class = UserCreationForm
    template_name = 'project/register.html'

    def form_valid(self, form):
        '''save the new User and login automatically'''
        response = super().form_valid(form)
        login(self.request, self.object, backend='django.contrib.auth.backends.ModelBackend')

        return response 

    def get_success_url(self):
        '''return the URL to display one instance of this model'''
        return reverse('project_add_keyword')

# Function-Based View
def todays_pick(request):
    '''Pick one random unrecommended paper per day for the user and render its page'''
    if not request.user.is_authenticated:
        return render(request, 'project/no_papers.html', {'message': "Please log in to see Today's Pick"})

    today = timezone.localdate()

    # Check if a paper was already recommended today
    pick = SavedPaper.objects.filter(keyword__user=request.user, recommended_on=today).first()

    # Otherwise, pick a random unrecommended paper from the vault
    if pick is None:
        pick = SavedPaper.objects.filter(keyword__user=request.user, recommended_on__isnull=True).order_by('?').first()
        if pick is not None:
            pick.recommended_on = today 
            pick.save()

    # No more paper left to recommend from the vault
    if pick is None:
        return render(request, 'project/no_papers.html', {'message': 'No papers left in the vault. Add a new keyword or paper!'})

    # Render the paper detail page directly
    review = Review.objects.filter(paper=pick.paper, user=request.user).first()
    context = {
        'paper': pick.paper,
        'saved_paper': pick,
        'review': review,
    }

    return render(request, 'project/paper_detail.html', context)

