from django.conf import settings
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import generics, permissions, status
from rest_framework.views import APIView

from apps.common.responses import api_response
from apps.users.models import User
from apps.users.serializers import (
    LoginSerializer,
    LogoutSerializer,
    PasswordChangeSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    TokenSerializerMixin,
    UserSerializer,
)


class RegisterView(TokenSerializerMixin, generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        summary="Register a user",
        description="Create a new user account and return JWT access and refresh tokens.",
        responses={201: OpenApiResponse(description="Registration successful.")},
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return api_response(
            success=True,
            message="Registration successful.",
            data={
                "user": UserSerializer(user).data,
                "tokens": self.get_tokens_for_user(user),
            },
            status_code=status.HTTP_201_CREATED,
        )


class LoginView(TokenSerializerMixin, APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        summary="Login",
        description="Authenticate with email and password and return JWT tokens.",
        request=LoginSerializer,
        responses={200: OpenApiResponse(description="Login successful.")},
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        return api_response(
            success=True,
            message="Login successful.",
            data={
                "user": UserSerializer(user).data,
                "tokens": self.get_tokens_for_user(user),
            },
            status_code=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        summary="Logout",
        description="Blacklist the supplied refresh token.",
        request=LogoutSerializer,
        responses={200: OpenApiResponse(description="Logout successful.")},
    )
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return api_response(
            success=True,
            message="Logout successful.",
            status_code=status.HTTP_200_OK,
        )


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

    @extend_schema(
        summary="Retrieve profile",
        description="Return the authenticated user's profile.",
    )
    def get(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_object())
        return api_response(
            success=True,
            message="Profile retrieved successfully.",
            data=serializer.data,
            status_code=status.HTTP_200_OK,
        )

    @extend_schema(
        summary="Update profile",
        description="Partially update the authenticated user's profile.",
    )
    def patch(self, request, *args, **kwargs):
        serializer = self.get_serializer(
            self.get_object(),
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return api_response(
            success=True,
            message="Profile updated successfully.",
            data=serializer.data,
            status_code=status.HTTP_200_OK,
        )


class PasswordChangeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        summary="Change password",
        description="Change the authenticated user's password after validating the old password.",
        request=PasswordChangeSerializer,
        responses={200: OpenApiResponse(description="Password changed successfully.")},
    )
    def post(self, request):
        serializer = PasswordChangeSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return api_response(
            success=True,
            message="Password changed successfully.",
            status_code=status.HTTP_200_OK,
        )


class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        summary="Request password reset",
        description="Send a password reset token to the user's email address. The development backend prints it to the console.",
        request=PasswordResetRequestSerializer,
        responses={200: OpenApiResponse(description="Password reset email sent.")},
    )
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = User.objects.filter(email__iexact=email, is_active=True).first()

        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = PasswordResetTokenGenerator().make_token(user)
            send_mail(
                subject="Password reset request",
                message=(
                    "Use these credentials to reset your password:\n"
                    f"uid: {uid}\n"
                    f"token: {token}\n"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )

        return api_response(
            success=True,
            message="If an account exists for this email, a reset message has been sent.",
            status_code=status.HTTP_200_OK,
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        summary="Confirm password reset",
        description="Validate a reset UID and token, then set a new password.",
        request=PasswordResetConfirmSerializer,
        responses={200: OpenApiResponse(description="Password reset successful.")},
    )
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return api_response(
            success=True,
            message="Password reset successful.",
            status_code=status.HTTP_200_OK,
        )
