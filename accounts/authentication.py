from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from accounts.jwt_service import JWTService


class JWTAuthentication(BaseAuthentication):

    www_authenticate_header = "Bearer"

    def authenticate(self, request):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return None
        token = header[7:].strip()
        if not token:
            return None
        user = JWTService.decode_access_token(token)
        if user is None:
            raise AuthenticationFailed("Недействительный или просроченный токен.")
        return (user, token)

    def authenticate_header(self, request):
        return self.www_authenticate_header
