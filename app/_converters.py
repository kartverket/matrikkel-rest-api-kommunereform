from re import search

from werkzeug.routing import BaseConverter, ValidationError

class PropertyConverter(BaseConverter):
    def __init__(self, url_map):
        super(PropertyConverter, self).__init__(url_map)
        self.regex = r'(?:[0-9]{4}\-[0-9]+\-[0-9]+\-[0-9]+\-[0-9]+)'

class QuantifierRangeConverter(BaseConverter):
    def __init__(self, url_map, quantifier):
        super(QuantifierRangeConverter, self).__init__(url_map)
        self.regex = r'(?:[0-9]{' + str(quantifier) + r'})'
