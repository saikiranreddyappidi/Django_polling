from django.urls import path
from . import views

app_name = "voters"

urlpatterns = [
    path("voting/", views.index, name="index"),
    path("details/<int:question_id>/", views.detail, name="detail"),
    path("results/<int:question_id>/", views.results, name="results"),
    path("vote/<int:question_id>/", views.vote, name="vote"),
    path("", views.question_list, name="question_list"),
    path("signup/", views.signup_view, name="signup"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("questions/new/", views.question_create, name="question_create"),
    path("questions/<int:question_id>/choices/new/", views.choice_create, name="choice_create"),
    path("questions/<int:question_id>/results/", views.live_results, name='live_results')
]