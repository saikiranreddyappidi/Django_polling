from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView, TokenRefreshView, TokenVerifyView,
)
from . import views as v

urlpatterns = [
    path("auth/register/", v.RegisterView.as_view(), name="api_register"),
    path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/token/verify/", TokenVerifyView.as_view(), name="token_verify"),

    path("questions/", v.QuestionListCreateView.as_view(), name="api_question_list"),
    path("questions/<int:pk>/", v.QuestionDetailView.as_view(), name="api_question_detail"),
    path("questions/<int:question_id>/choices/", v.ChoiceListCreateView.as_view()),
    path("questions/<int:question_id>/vote/", v.VoteView.as_view(), name="api_vote"),
    path("questions/<int:question_id>/results/", v.ResultsView.as_view(), name="api_results"),
    path("choices/<int:pk>/", v.ChoiceDetailView.as_view()),
]