from django.shortcuts import render
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.generics import CreateAPIView, ListAPIView, RetrieveAPIView, RetrieveUpdateDestroyAPIView, \
    ListCreateAPIView, UpdateAPIView, DestroyAPIView
from rest_framework.pagination import CursorPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.models import Question
from apps.serializers import SendSmsCodeSerializer, VerifySmsCodeSerializer, QuestionModelSerializer
from apps.utils import random_code, send_sms_code, check_sms_code

@extend_schema(tags=['Auth Token'])
class SendCodeAPIView(APIView):
    serializer_class = SendSmsCodeSerializer
    authentication_classes = ()

    def post(self, request, *args, **kwargs):
        serializer = SendSmsCodeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        code = random_code()
        phone = serializer.data['phone']
        send_sms_code(phone, code)

        return Response({"message": "sent sms code"})


@extend_schema(tags=['Auth Token'])
class LoginAPIView(APIView):
    serializer_class = VerifySmsCodeSerializer
    authentication_classes = ()

    def post(self, request, *args, **kwargs):
        serializer = VerifySmsCodeSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)

        is_valid_code = check_sms_code(**serializer.data)
        if not is_valid_code:
            return Response({"message": "invalid code"}, status.HTTP_400_BAD_REQUEST)

        return Response(serializer.get_data)


@extend_schema(tags=['Question'])
class QuestionRandomAPIView(ListAPIView):
    queryset = Question.objects.all().order_by('?')[:30]
    serializer_class = QuestionModelSerializer
    permission_classes = IsAuthenticated,


@extend_schema(tags=['Question'])
class QuestionListAPIView(ListAPIView):
    queryset = Question.objects.all()
    serializer_class = QuestionModelSerializer
    permission_classes = IsAuthenticated,


@extend_schema(tags=['Question'])
class QuestionUpdateAPIView(UpdateAPIView):
    queryset = Question.objects.all()
    serializer_class = QuestionModelSerializer
    permission_classes = IsAuthenticated,

    def patch(self, request, *args, **kwargs):
        user = request.user
        instance = self.get_object()
        if user.type == user.Type.STUDENT:
            return Response({"message": "ozgartira olmaysaiz!"})
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)


@extend_schema(tags=['Question'])
class QuestionCreateAPIView(CreateAPIView):
    queryset = Question.objects.all()
    serializer_class = QuestionModelSerializer
    permission_classes = IsAuthenticated,

    def post(self, request, *args, **kwargs):
        user = request.user
        instance = self.get_object()
        if user.type == user.Type.STUDENT:
            return Response({"message": "Yarata olmaysiz!"})
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data)


@extend_schema(tags=['Question'])
class QuestionDestroyAPIView(DestroyAPIView):
    queryset = Question.objects.all()
    serializer_class = QuestionModelSerializer
    permission_classes = IsAuthenticated,

    def delete(self, request, *args, **kwargs):
        instance = self.get_object()
        user = request.user
        if user.type == user.Type.STUDENT:
            return Response({"message": "ochira olmaysiz!"})
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_destroy(serializer)
        return Response(serializer.data)


