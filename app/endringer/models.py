from marshmallow import pre_dump, Schema, ValidationError
from marshmallow.fields import Field, String
from marshmallow.validate import Length

class Matrix(Field):
    def _serialize(self, value, attr, obj, **kwargs):
        if value is None:
            return ''
        return value.replace('-', '/').replace('/', '-', 1)
    def _deserialize(self, value, attr, data, **kwargs):
        return value.replace('/', '-')

class SearchArgs(Schema):
    search = String(data_key='sok', validate=Length(min=1))

class Base(Schema):
    type = String(attribute='_source.type', required=True)

class Eiendom(Base):
    erstatter = Matrix(attribute='_source.fra', required=True)
    erstattetav = Matrix(attribute='_source.til', required=True)
    id = String()
    nummer = Matrix()

    @pre_dump
    def pre(self, data, **kwargs):
        fields = self.only if self.only else self.fields
        if 'erstatter' in fields:
            data['id'] = data['_source']['til']
            data['nummer'] = data['_source']['til']
        else:
            data['id'] = data['_source']['fra']
            data['nummer'] = data['_source']['fra']
        return data

class Kommune(Base):
    id = String(attribute='_source.knr', required=True)
    navn = String(attribute='_source.kommune', required=True)
    fylke = String(attribute='_source.fylke', required=True)
    erstattetav = String(attribute='_source.erstattetav')
    gyldigtil = String(attribute='_source.gyldigtil')
