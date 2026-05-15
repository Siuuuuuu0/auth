from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.jwt_service import JWTService
from accounts.serializers import (
    ChangePasswordSerializer,
    LoginSerializer,
    LogoutSerializer,
    ProfileSerializer,
    ProfileUpdateSerializer,
    RefreshTokenSerializer,
    RegisterSerializer,
)


class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        access = JWTService.create_access_token(user)
        refresh, _ = JWTService.create_refresh_token(user)
        return Response(
            {
                "user": ProfileSerializer(user).data,
                "access_token": access,
                "refresh_token": refresh,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        access = JWTService.create_access_token(user)
        refresh, _ = JWTService.create_refresh_token(user)
        return Response(
            {
                "user": ProfileSerializer(user).data,
                "access_token": access,
                "refresh_token": refresh,
            }
        )


class LogoutView(APIView):
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        JWTService.revoke_refresh_token(serializer.validated_data["refresh_token"])
        return Response({"detail": "Выход выполнен."}, status=status.HTTP_200_OK)


class RefreshTokenView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RefreshTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tokens = JWTService.rotate_refresh_token(serializer.validated_data["refresh_token"])
        if tokens is None:
            return Response(
                {"detail": "Недействительный или просроченный refresh-токен."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response(tokens)


class MeView(APIView):
    def get(self, request):
        return Response(ProfileSerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(ProfileSerializer(request.user).data)

    def delete(self, request):
        user = request.user
        user.is_active = False
        user.save(update_fields=["is_active", "updated_at"])
        refresh = request.data.get("refresh_token")
        if refresh:
            JWTService.revoke_refresh_token(refresh)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ChangePasswordView(APIView):
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"detail": "Пароль успешно изменён."})
