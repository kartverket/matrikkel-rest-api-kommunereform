from elasticsearch import Elasticsearch
from flask import Flask

from ._converters import PropertyConverter, QuantifierRangeConverter

app = Flask(__name__)
app.config.update(
    HOSTS='159.162.48.200,159.162.48.201',
    INDEX='endringer-steder',
)
app.url_map.converters['property'] = PropertyConverter
app.url_map.converters['quantifier'] = QuantifierRangeConverter

app.es = Elasticsearch(app.config['HOSTS'].split(','))

from .admenhet import bp as admenhet_bp
app.register_blueprint(admenhet_bp, url_prefix='/admenhet')

from .endringer import bp as endringer_bp
app.register_blueprint(endringer_bp, url_prefix='/endringer')

@app.route('/')
def index():
    return 'Endringer'
