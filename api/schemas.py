import api.models as models
from marshmallow import Schema, fields
from marshmallow_mongoengine import ModelSchema
from werkzeug.exceptions import BadRequest

PATCH_ATTRIBUTES = ('disabled',)
EXCLUDE_ATTRIBUTES_FOR_UPDATE = ('disabled',)


class ProvinceSchema(ModelSchema):
    class Meta:
        model = models.Province
        dump_only = ('id',)


class CitySchema(ModelSchema):
    class Meta:
        model = models.City
        load_only = ('province',)
        dump_only = ('id',)


class AddressLoadSchema(Schema):
    province = fields.String()
    city = fields.String()
    area = fields.String()


class DiscountSchema(ModelSchema):
    class Meta:
        model = models.Discount

    min = fields.Float(required=True)
    discount_amt = fields.Float()


class PriceSchema(ModelSchema):
    class Meta:
        model = models.Price

    rate = fields.Float(required=True)
    discounts = fields.List(fields.Nested(DiscountSchema()))


def validate_quantity(n):
    if n <= 0:
        raise BadRequest("Quantity must be greater than 0.")


class ChargeSchema(ModelSchema):
    class Meta:
        model = models.Charge

    min = fields.Float(required=True)
    unit = fields.String(default='kgs')
    inc_factor = fields.Float(required=True, validate=validate_quantity)
    rate = fields.Float(required=True)


class WeightSchema(ModelSchema):
    class Meta:
        model = models.Weight

    weight_increment_threshold = fields.Float(required=True)
    charges = fields.List(fields.Nested(ChargeSchema))
    max_shipping_charge = fields.Float()


class AreaSchema(ModelSchema):
    class Meta:
        model = models.Area
        load_only = ('city',)
        dump_only = ('id',)

    name = fields.String(required=True)
    price = fields.Nested(PriceSchema)
    weight = fields.Nested(WeightSchema)
    max_shippable_weight = fields.Float(required=True)


class AddressDumpSchema(Schema):
    province = fields.Nested(ProvinceSchema)
    city = fields.Nested(CitySchema)
    area = fields.Nested(AreaSchema, only=('max_shippable_weight', 'disabled', 'name', 'id'))


class AreaSchemaV2(ModelSchema):
    class Meta:
        model = models.Area
        load_only = ('city',)
        dump_only = ('id',)


class AreaBulkUpdateSchema(Schema):
    provinces = fields.List(fields.String)
    cities = fields.List(fields.String)
    areas = fields.List(fields.String)
    updates = fields.Nested(AreaSchemaV2, exclude=('name',))


class SmokeSchema(ModelSchema):
    class Meta:
        model = models.Smoke
        exclude = ("id",)
