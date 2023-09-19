from elasticsearch_dsl import Q, Search
from flask import abort, Blueprint, current_app, jsonify

from .models import Fylke, Kommune

bp = Blueprint(__name__, 'admenhet')

@bp.route('/fylker')
def fylker():
    query = {}
    query['filter'] = Q('term', type='kommune')
    query['must_not'] = Q('exists', field='gyldigtil')

    search = Search(using=current_app.es, index=current_app.config['INDEX']).extra(size=0)
    search.query = Q('bool', **query)
    search.aggs.bucket('items', 'terms', field='fnr', order={'_term':'asc'}, size=99) \
          .bucket('TOP_HITS', 'top_hits', size=1, _source=['fnr', 'fylke'])

    try:
        r = search.execute()
        data = Fylke(many=True).dump(r.aggregations['items'].buckets)
    except Exception as e:
        abort(500, ';'.join(e.args))

    return jsonify(data=data)

@bp.route('/kommuner')
def kommuner():
    query = {}
    query['filter'] = Q('term', type='kommune')
    query['must_not'] = Q('exists', field='gyldigtil')

    search = Search(using=current_app.es, index=current_app.config['INDEX'])
    search.query = Q('bool', **query)

    try:
        data = Kommune(many=True).dump(search.scan())
    except Exception as e:
        abort(500, ';'.join(e.args))

    return jsonify(data=data, links=links)

@bp.route('/')
def index():
    return 'admenhet'
