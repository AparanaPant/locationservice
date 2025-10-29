import logging
import traceback
from time import strftime

from flask import jsonify, request
from marshmallow import ValidationError as maValidationError
from mongoengine import ValidationError

from api.logger import file_handler

logger = logging.getLogger()
logger.setLevel(logging.ERROR)
logger.addHandler(file_handler)


class BaseError(Exception):
    def __init__(self, code=400, message="", status="", field=None):
        Exception.__init__(self)
        self.code = code
        self.message = message
        self.status = status
        self.field = field
        self.success = False

    def to_dict(self):
        return {
            "code": self.code,
            "message": self.message,
            "status": self.status,
            "field": self.field,
            "success": self.success
        }


class EntityDoesntExistError(BaseError):
    def __init__(self, message="Entity with requested id doesn't exist in system",
                 code=400,
                 status="ENTITY_DOESNT_EXIST"):
        super().__init__(self)
        self.message = message if message is not None else "Entity with requested id doesn't exist in system"
        self.code = code
        self.status = status
        self.success = False

    def to_dict(self):
        return {
            "message": self.message,
            "code": self.code,
            "status": self.status,
            "success": self.success
        }


class BadRequest(BaseError):
    def __init__(self, message='invalid query string', code=400, status='INVALID_PARAMETER'):
        super().__init__(self)
        self.message = message
        self.code = code
        self.status = status


class AppValidationError(BaseError):
    def __init__(self, field, message="Invalid field"):
        BaseError.__init__(self)
        self.code = 400
        self.message = message
        self.status = "INVALID_FIELD"
        self.field = field


def register_handlers(app):
    @app.errorhandler(BadRequest)
    def handle_error(e):
        return jsonify(e.__dict__), e.__dict__['code']

    @app.errorhandler(EntityDoesntExistError)
    def handle_error(e):
        return jsonify(e.__dict__), e.__dict__['code']

    @app.errorhandler(maValidationError)
    def validation_error(error):
        app_validation_error = AppValidationError(error.messages).to_dict()
        return jsonify(app_validation_error), app_validation_error['code']

    @app.errorhandler(ValidationError)
    def validation_error(error):
        app_validation_error = AppValidationError(error.message).to_dict()
        return jsonify(app_validation_error), app_validation_error['code']

    @app.errorhandler(Exception)
    def handle_error(e):
        print(e)
        """ Logging after every Exception. """
        ts = strftime('[%Y-%b-%d %H:%M]')
        tb = traceback.format_exc()
        logger.error('%s %s %s %s %s 5xx INTERNAL SERVER ERROR\n%s',
                     ts,
                     request.remote_addr,
                     request.method,
                     request.scheme,
                     request.full_path,
                     tb)
        return jsonify(
            {"message": "Ouch! Something went wrong. Sorry for the inconvenience, please try again later."}), 500
