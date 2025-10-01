from django.http import JsonResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
import jwt
from django.conf import settings
from django.contrib.auth.models import User

def jwt_required(f):
    def wrap(request, *args, **kwargs):
        token = request.headers.get('Authorization')
        if token is None:
            return JsonResponse({'error': 'Token missing'}, status=401)
        
        try:
            payload = jwt.decode(token.split(' ')[1], settings.SECRET_KEY, algorithms=['HS256'])
            user = User.objects.get(id=payload['user_id'])
            request.user = user
        except jwt.ExpiredSignatureError:
            return JsonResponse({'error': 'Token expired'}, status=401)
        except jwt.InvalidTokenError:
            return JsonResponse({'error': 'Invalid token'}, status=401)

        return f(request, *args, **kwargs)
    
    return wrap