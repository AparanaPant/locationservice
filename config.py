import os


class Config(object):
    TESTING = False


class ProductionConfig(Config):
    MONGODB_SETTINGS = {"db": os.environ.get("DB_NAME"),
                        "host": os.environ.get("DB_HOST")}


class DevelopmentConfig(Config):
    MONGODB_SETTINGS = {"db": os.environ.get("DB_NAME"),
                        "host": os.environ.get("DB_HOST")}


class TestingConfig(Config):
    MONGODB_SETTINGS = {"db": 'location',
                        "host": 'localhost',
                        'alias': 'default'}
    TESTING = True
