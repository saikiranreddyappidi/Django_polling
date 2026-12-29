from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status, viewsets, generics

from ..models import Question
from .serializers import QuestionSerializer, ChoiceSerializer
from .permissions import *
from rest_framework.views import APIView


@api_view(['GET', 'POST'])
def question_list_api(request):
    if request.method == 'GET':
        questions = Question.objects.all()
        serializer = QuestionSerializer(questions, many=True)
        return Response(serializer.data)
    serializer = QuestionSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer
    permission_classes = [IsCreatorOrReadOnly, IsOwnerOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    def perform_update(self, serializer):
        return super().perform_update(serializer)

    def perform_destroy(self, instance):
        return super().perform_destroy(instance)


class QuestionAPIView(APIView):
    def get(self, request):
        return Response({
            "message":"ok"
        })

    def post(self, request):
        return Response({
            "message":"ok"
        })

    def put(self, request):
        return Response({
            "message":"ok"
        })
    def patch(self, request):
        return Response({
            "message":"ok"
        })
    def delete(self, request):
        return Response({
            "message":"ok"
        })
    


class QuestionListView(generics.ListAPIView):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer