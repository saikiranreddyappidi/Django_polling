# polls/views.py
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.forms import AuthenticationForm
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from .forms import SignUpForm, QuestionForm, ChoiceForm
from .models import Question, Choice, Vote
from django.utils import timezone
from django.contrib.auth.models import Group
from django.db.models import Count



def signup_view(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        # voters, _ = Group.objects.get_or_create(name="Voters")
        # user.groups.add(voters)
        login(request, user)
        return redirect("voters:question_list")
    return render(request, "signup.html", {"form": form})


def login_view(request):
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect(request.GET.get("next") or "voters:question_list")
    return render(request, "login.html", {"form": form})

def logout_view(request):
    if request.method == "POST":
        logout(request)
    return redirect("voters:login")

@login_required
@permission_required('voters.view_question', raise_exception=True)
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




@login_required
def detail(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    return render(request, 'detail.html', {'question': question.question_text})

@login_required
@permission_required('voters.view_question', raise_exception=True)
def results(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    votes = Vote.objects.filter(question=question).count()
    return render(request, 'results.html', {'question': question.question_text, 'votes': votes})

@login_required
@permission_required('voters.add_vote', raise_exception=True)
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
        Vote.objects.create(
            question=question,
            choice=selected_choice,
            user=request.user,
        )
        return render(request, 'results.html', {
            'question': question.question_text,
            'votes': selected_choice.vote_set.count(),
        })



@login_required
def question_list(request):
    questions = Question.objects.select_related("created_by").order_by("-pub_date")
    return render(request, "question_list.html", {"questions": questions})

@login_required
@permission_required('voters.add_question', raise_exception=True)
def question_create(request):
    form = QuestionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        question = form.save(commit=False)
        question.created_by = request.user
        question.pub_date = timezone.now()
        question.save()
        messages.success(request, "Question created. Now add choices.")
        return redirect("voters:choice_create", question_id=question.id)
    return render(request, "question_form.html", {"form": form})

@login_required
@permission_required('voters.add_choice', raise_exception=True)
def choice_create(request, question_id):
    question = get_object_or_404(Question, pk=question_id, created_by=request.user)
    form = ChoiceForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        choice = form.save(commit=False)
        choice.question = question
        choice.save()
        messages.success(request, "Choice added.")
        return redirect("voters:choice_create", question_id=question.id)
    return render(request, "choice_form.html", {"form": form, "question": question})


def json_response(request):
    questions = Question.objects.all().values('id', 'question_text', 'pub_date')
    return JsonResponse(list(questions), safe=False)


# voters/views.py (add)
@login_required
def live_results(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    initial_results = list(
        question.choice_set.annotate(votes_count=Count("vote"))
        .values("id", "choice_text", "votes_count")
    )
    return render(request, "live_results.html", {
        "question": question,
        "initial_results": initial_results,
    })
