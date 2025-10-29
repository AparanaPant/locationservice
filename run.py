import os

from dotenv import load_dotenv

from api.app import create_app

load_dotenv('.env')

app = create_app(os.environ.get("CONFIG"))
