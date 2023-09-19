import re

from elasticsearch_dsl import MultiSearch, Q, Search
from flask import abort, Blueprint, current_app, jsonify, request

from .models import Eiendom, Kommune, SearchArgs, ValidationError

bp = Blueprint(__name__, 'endringer')

def booster(value, boost):
    if boost == 1:
        return value
    return {
        'boost': boost,
        'value': value,
    }

@bp.route('/<property:id>')
def eiendom(id):
    code = 200
    data = {}
    message = 'Ok'

    query = {'should':[
        Q('term', fra=id),
        Q('term', til=id),
    ]}

    search = Search(using=current_app.es, index=current_app.config['INDEX'])
    search.query = Q('bool', **query)
    res = search.execute()

    if res.hits.total == 0:
        abort(404)
    hit = res.hits.hits[0]

    dump_fields = ['nummer', 'id', 'type']
    if hit['_source']['fra'] == id:
        dump_fields.append('erstattetav')
    if hit['_source']['til'] == id:
        dump_fields.append('erstatter')
    data = Eiendom(only=dump_fields).dump(hit)

    return jsonify(code=code, data=data, message=message)

@bp.route('/<quantifier(4):id>')
def kommune(id):
    code = 200
    data = {}
    message = 'Ok'

    msearch = MultiSearch(using=current_app.es, index=current_app.config['INDEX'])
    msearch = msearch.add(Search().filter('term', knr=id))
    msearch = msearch.add(Search().filter('term', erstattetav=id))
    msearch = msearch.add(Search().filter('term', erstatter=id))
    responses = msearch.execute()

    if responses[0].hits.total == 0:
        abort(404)

    data = {}
    data['kommune'] = Kommune(exclude=('erstattetav',)).dump(responses[0].hits.hits[0])
    if responses[1].hits.total > 0:
        data['erstatter'] = Kommune(many=True, exclude=('erstattetav',)).dump(responses[1].hits.hits)
    if responses[2].hits.total > 0:
        data['erstattetav'] = Kommune(many=True).dump(responses[2].hits.hits)

    return jsonify(code=code, data=data, message=message)

@bp.route('/')
def index():
    code = 200
    data = []
    message = 'Ok'

    try:
        args = SearchArgs().load(request.args.to_dict())
    except ValidationError as e:
        return jsonify(code=400, data=[], message=str(e.messages))

    if 'search' not in args:
        return jsonify(code=200, data=[], message='Ok')

    pattern = ( r'^' +
                r'([0-9]{4})' +
                r'(?:[\/|\-|\.|\_]){1}' +
                r'([1-9]{1}[0-9]*)?' +
                r'(?:[\/|\-|\.|\_])?' +
                r'([1-9]{1}[0-9]*)?' +
                r'(?:[\/|\-|\.|\_])?' +
                r'([0-9]+)?' +
                r'(?:[\/|\-|\.|\_])?' +
                r'([0-9]+)?' +
                r'$' )
    matches = re.search(pattern, args['search'].strip())

    query = {
        'must': [],
        'should': [],
        'filter': [],
        'must_not': [],
    }

    if matches:
        schema = Eiendom(many=True, only=('id','nummer','type'))#, only=('id','nummer','type'))
        val = '-'.join(filter(lambda val: val is not None, matches.groups()))

        query['filter'].append(Q('term', type='eiendom'))
        query['should'].append(Q('prefix', fra=val))
        query['should'].append(Q('prefix', til=val))
    else:
        schema = Kommune(many=True, only=('fylke', 'gyldigtil', 'id', 'navn', 'type'))
        words = args['search'].strip().lower().split(' ')

        query['filter'].append(Q('term', type='kommune'))

        for word in words:
            if word.isnumeric():
                query['must'].append(Q('prefix', knr=word))
            else:
                query['should'].append(Q('term', kommune=booster(word, 4)))
                query['should'].append(Q('prefix', kommune=booster(word, 3)))
                query['should'].append(Q('term', kommune__ngram=booster(word, 2)))
                query['should'].append(Q('term', fylke=booster(word, 3)))
                query['should'].append(Q('prefix', fylke=booster(word, 2)))
                query['should'].append(Q('term', fylke__ngram=booster(word, 1)))

    search = Search(using=current_app.es, index=current_app.config['INDEX']).extra(min_score=1)
    search.query = Q('bool', **query)

    try:
        res = search.execute()
    except:
        code = 500
        message = 'Fikk ikke kontakt med ES.'

    data = schema.dump(res.hits.hits)
    return jsonify(code=code, data=data, message=message)
