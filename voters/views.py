from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from .models import Question, Choice
from django.template import loader
from django.db import models


# Create your views here.


# it should return latest 5 questions in the database, but for now it returns a simple string
def index(request):
    latest_question_list = Question.objects.order_by('-pub_date')[:5]
    # template = loader.get_template('index.html')
    context = {
        'latest_question_list': latest_question_list,
    }
    # return HttpResponse(template.render(context, request))
    # return HttpResponse(f'Latest questions:\n {combined}')
    return render(request, 'index.html', context)




# retrive the question text from id;
def detail(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    return render(request, 'detail.html', {'question': question.question_text})


def results(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    votes = question.choice_set.aggregate(total_votes=models.Sum('votes'))['total_votes'] or 0
    return render(request, 'results.html', {'question': question.question_text, 'votes': votes})


def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    try:
        selected_choice = question.choice_set.get(pk=request.POST['choice'])
    except (KeyError, Choice.DoesNotExist):
        # Redisplay the question voting form.
        return render(request, 'votes.html', {
            'question': question,
            'error_message': "You didn't select a choice.",
        })
    else:
        selected_choice.votes += 1
        selected_choice.save()
        return render(request, 'results.html', {'question': question.question_text, 'votes': selected_choice.votes})