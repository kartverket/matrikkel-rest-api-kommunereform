from marshmallow import pre_dump, Schema, ValidationError
from marshmallow.fields import Constant, String

class TopHits(Schema):
    @pre_dump
    def top_hits(self, data):
        if 'TOP_HITS' in data and len(data['TOP_HITS']) > 0:
            data = data['TOP_HITS'][0]
        return data

class Fylke(TopHits):
    fnr = String()
    fylke = String()
    type = Constant('fylke')

class Kommune(Fylke):
    knr = String()
    kommune = String()
    type = Constant('kommune')
