from flask import Flask

app = Flask(__name__)

from . import vision, nlp, realtime  # noqa: E402, F401
