import json
import api.managers as managers
import api.models as models
import api.schemas as schemas
from api.jwt_tools import token_required
from flask import request
from flask_restful import Resource


class AddressResource(Resource):
    def get(self):
        ids = schemas.AddressLoadSchema().load(request.args)
        payload = {"province": models.Province.find_by_id_or_404(ids.get("province")),
                   "city": models.City.find_by_id_or_404(ids.get("city")),
                   "area": models.Area.find_by_id_or_404(ids.get("area"))
                   }
        return schemas.AddressDumpSchema().dump(payload)


class AreaResource(Resource):
    @token_required
    def get(self, area_id):
        area = models.Area.find_by_id_or_404(area_id)
        weight = request.args.get('total_weight', type=float)
        price = request.args.get('price', type=float)
        if (weight and price) is not None:
            return managers.DeliveryChargeManager(weight, price, area).get_delivery_charge()
        return schemas.AreaSchema().dump(area)

    @token_required
    def put(self, area_id):
        area = models.Area.find_by_id_or_404(area_id)
        updated_area = schemas.AreaSchema(exclude=schemas.EXCLUDE_ATTRIBUTES_FOR_UPDATE).update(area, request.json)
        updated_area.save()
        return schemas.AreaSchema().dump(updated_area)

    @token_required
    def patch(self, area_id):
        area = models.Area.find_by_id_or_404(area_id)
        updated_area = schemas.AreaSchema(only=schemas.PATCH_ATTRIBUTES).update(area, request.json)
        updated_area.save()
        return schemas.AreaSchema(only=schemas.PATCH_ATTRIBUTES).dump(updated_area)


class AreasResource(Resource):
    @token_required
    def get(self):
        parent_id = request.args.get('parent_id')
        if parent_id:
            areas = models.Area.find_by_parent_id(parent_id, request.args.get('disabled'))
        else:
            areas = models.Area.get_all_areas(request.args.get('disabled'))
        return schemas.AreaSchema(many=True).dump(areas)

    @token_required
    def put(self):
        managers.update_areas(schemas.AreaBulkUpdateSchema(partial=True).load(request.json))
        return {"message": "Areas have been updated successfully!"}


class CitiesResource(Resource):
    @token_required
    def get(self):
        parent_id = request.args.get('parent_id')
        if parent_id:
            cities = models.City.find_by_parent_id(parent_id, request.args.get('disabled'))
        else:
            cities = models.City.get_all_cities(request.args.get('disabled'))
        return schemas.CitySchema(many=True).dump(cities)


class CityResource(Resource):
    @token_required
    def get(self, city_id):
        return schemas.CitySchema().dump(models.City.find_by_id_or_404(city_id))

    @token_required
    def put(self, city_id):
        city = models.City.find_by_id_or_404(city_id)
        updated_city = schemas.CitySchema(exclude=schemas.EXCLUDE_ATTRIBUTES_FOR_UPDATE).update(city, request.json)
        return schemas.CitySchema().dump(updated_city.save())

    @token_required
    def patch(self, city_id):
        city = schemas.CitySchema(only=schemas.PATCH_ATTRIBUTES).load(request.json)
        managers.disable_or_enable_city(city_id, city.disabled)
        return request.json


class CreateAreaResource(Resource):
    @token_required
    def post(self, city_id):
        models.City.find_by_id_or_404(city_id)
        for area in request.json:
            area['city'] = city_id
        areas = schemas.AreaSchema(many=True).load(request.json)
        for area in areas:
            area.save()
        return schemas.AreaSchema(many=True).dump(areas)


class CreateCityResource(Resource):
    @token_required
    def post(self, province_id):
        models.Province.find_by_id_or_404(province_id)
        for city in request.json:
            city['province'] = province_id
        cities = schemas.CitySchema(many=True).load(request.json)
        for city in cities:
            city.save()
        return schemas.CitySchema(many=True).dump(cities)


class ProvinceResource(Resource):
    @token_required
    def get(self, province_id):
        return schemas.ProvinceSchema().dump(models.Province.find_by_id_or_404(province_id))

    @token_required
    def put(self, province_id):
        province = models.Province.find_by_id_or_404(province_id)
        updated_province = schemas.ProvinceSchema(exclude=schemas.EXCLUDE_ATTRIBUTES_FOR_UPDATE).update(province,
                                                                                                        request.json)
        return schemas.ProvinceSchema().dump(updated_province.save())

    @token_required
    def patch(self, province_id):
        province = schemas.ProvinceSchema(only=schemas.PATCH_ATTRIBUTES).load(request.json)
        managers.disable_or_enable_province(province_id, province.disabled)
        return request.json


class ProvincesResource(Resource):
    @token_required
    def get(self):
        return schemas.ProvinceSchema(many=True).dump(models.Province.get_all_provinces(request.args.get('disabled')))

    @token_required
    def post(self):
        provinces = schemas.ProvinceSchema(many=True).load(request.json)
        for province in provinces:
            province.save()
        return schemas.ProvinceSchema(many=True).dump(provinces)


class SmokeTestResource(Resource):
    @classmethod
    def get(cls):
        schema = schemas.SmokeSchema(many=True)
        return schema.dump(models.Smoke.objects)

    @classmethod
    def post(cls):
        schema = schemas.SmokeSchema()
        smoke = schema.load(request.json)
        smoke.save()
        return schema.dump(smoke)


class UpdateData:
    def __init__(self):
        self.province = None
        self.city = None

    def update(self):
        # connect(host="mongodb+srv://jeevee:root@cluster0.e7fnc.mongodb.net/location-v2?retryWrites=true&w=majority")
        details = json.load(open("address.json"))

        for data in details:

            if data.get('Province') != "":
                province = data.get('Province')
                if province:
                    self.province = models.Province(name=province).save()
            if data.get('city') != "":
                city = data.get('city')
                if city:
                    self.city = models.City(name=city, province=self.province).save()
            price = models.Price(rate=data.get('base_rate'),
                                 discounts=[models.Discount(min=0.0, max=1000.0, discount_amt=0.0),
                                            models.Discount(min=1000.0, discount_amt=data["discount_nrs"])])
            weight = models.Weight(max_shipping_charge=2000, weight_increment_threshold=data["increment_threshold"],
                                   charges=[models.Charge(unit="kgs", inc_factor=0.0, min=0, max=2.0, rate=0.0),
                                            models.Charge(unit="kgs", inc_factor=data["Inc_factor"], min=2.0,
                                                          rate=data["inc_rate"])])
            area = models.Area(name=data['area'], price=price, weight=weight,
                               discount_percentage=float(data["discount"]),
                               max_shippable_weight=100.0, city=self.city).save()


class UpdateDataResource(Resource):
    @classmethod
    def get(cls):
        UpdateData().update()
        return {"msg": "data updated"}
