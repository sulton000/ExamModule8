from django.urls import path

from apps.views import SendCodeAPIView, LoginAPIView, QuestionRandomAPIView, QuestionDestroyAPIView, \
    QuestionCreateAPIView, QuestionUpdateAPIView, QuestionListAPIView

urlpatterns = [
    path('auth/send-code', SendCodeAPIView.as_view(), name='send-code'),
    path('auth/verify-code', LoginAPIView.as_view(), name='verify-code'),
    path('test/random', QuestionRandomAPIView.as_view(), name='questions'),
    path('question/<uuid:pk>', QuestionDestroyAPIView.as_view(), name='question_delete'),
    path('question/<uuid:pk>', QuestionUpdateAPIView.as_view(), name='question_update'),
    path('questions', QuestionListAPIView.as_view(), name='questions'),
    path('question/<uuid:pk>', QuestionCreateAPIView.as_view(), name='question_create'),
]
