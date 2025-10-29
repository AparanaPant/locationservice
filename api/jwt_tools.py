import os
from functools import wraps

import jwt
from flask import request


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if "Authorization" in request.headers:
            token = request.headers["Authorization"].split(" ")[1]
        if not token:
            return {
                       "message": "Authentication Token is missing!",
                       "data": None,
                       "error": "Unauthorized"
                   }, 401
        try:
            jwt.decode(token, os.environ.get('JWT_SECRET_KEY'), algorithms='HS256')
        except Exception as e:
            return {
                       "message": "oops! Something went wrong.",
                       "data": None,
                       "error": str(e)
                   }, 500
        jwt.decode(token, os.environ.get('JWT_SECRET_KEY'), algorithms='HS256')
        return f(*args, **kwargs)

    return decorated
