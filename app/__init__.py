from elasticsearch import Elasticsearch
from flask import Flask, send_file

from ._converters import PropertyConverter, QuantifierRangeConverter

app = Flask(__name__)
app.config.from_prefixed_env()
app.url_map.converters['property'] = PropertyConverter
app.url_map.converters['quantifier'] = QuantifierRangeConverter

app.es = Elasticsearch(
    hosts=app.config['HOSTS'].split(',') if app.config['HOSTS'] else ['http://localhost:9200'],
    http_auth=app.config['AUTH'].split(',') if app.config['AUTH'] else None,
)

from .endringer import bp as endringer_bp
app.register_blueprint(endringer_bp, url_prefix='/endringer')

@app.route('/openapi.json')
def openapi():
    return send_file('static/openapi.json')

@app.route('/')
def index():
    return send_file('static/index.html')

