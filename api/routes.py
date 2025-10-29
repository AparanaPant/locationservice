from flask import Blueprint
from flask_restful import Api

import api.resources as resources

api_bp = Blueprint('location_api', __name__)
api = Api(api_bp)

api.add_resource(resources.ProvincesResource, "/provinces")
api.add_resource(resources.CitiesResource, "/cities")
api.add_resource(resources.AreasResource, "/areas")
api.add_resource(resources.ProvinceResource, "/province/<province_id>")
api.add_resource(resources.CityResource, "/city/<city_id>")
api.add_resource(resources.AreaResource, "/area/<area_id>")
api.add_resource(resources.CreateAreaResource, "/area/city/<city_id>")
api.add_resource(resources.CreateCityResource, "/city/province/<province_id>")
api.add_resource(resources.AddressResource, "/address")
api.add_resource(resources.SmokeTestResource, "/smokes")
# api.add_resource(resources.UpdateDataResource, "/update")
