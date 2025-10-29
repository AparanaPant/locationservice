import json
import math

import api.models as models
from werkzeug.exceptions import BadRequest


class DeliveryChargeManager:
    def __init__(self, weight=None, price=None, address=None):
        self.total_price = price
        self.total_weight = weight
        self.address = address
        self.price_ranges = None
        self.weight_ranges = None
        self.delivery_charge = None
        self.weight_increment_threshold = None
        self.max_shipping_charge = None
        self.discount = None
        self.max_shippable_weight = 0.0

    def get_delivery_charge(self):
        if self.total_weight and self.address.max_shippable_weight:
            if self.total_weight > self.address.max_shippable_weight:
                raise BadRequest(f"Weight greater than {self.address.max_shippable_weight} is not shippable")
        try:
            self.map_price_variables_of_area()
            self.calculate_delivery_charge_by_distance()
            self.calculate_delivery_charge_by_weight()
            if self.discount:
                self.delivery_charge = self.delivery_charge - self.delivery_charge * (self.discount / 100.00)
            return {"delivery_charge": round(self.delivery_charge, 2) or 0.0}
        except Exception:
            return {"delivery_charge": 0.0}

    def calculate_delivery_charge_by_weight(self):
        if self.total_weight > self.weight_increment_threshold:
            self.delivery_charge = self.max_shipping_charge
            return
        for weight_range in self.weight_ranges:
            max = weight_range.max
            min = weight_range.min
            inc_factor = weight_range.inc_factor
            if max and (min is not None):
                try:
                    if self.total_weight > max:
                        no_of_times_increased = int((max - min) / inc_factor)
                        self.delivery_charge = self.delivery_charge + weight_range.rate * no_of_times_increased
                    elif self.total_weight > min:
                        no_of_times_increased = math.ceil((self.total_weight - min) / inc_factor)
                        self.delivery_charge = self.delivery_charge + weight_range.rate * no_of_times_increased
                except ZeroDivisionError:
                    raise BadRequest("Inc factor for the given address is not valid")

    def calculate_delivery_charge_by_distance(self):
        if self.total_price:
            for price_range in self.address.price.discounts:
                max = price_range.max
                min = price_range.min
                if max and (min is not None) and min < self.total_price <= max:
                    self.delivery_charge = self.delivery_charge - (price_range.discount_amt or 0.0)
                    break
                elif (min is not None) and not max and min < self.total_price:
                    self.delivery_charge = self.delivery_charge - (price_range.discount_amt or 0.0)
                    break

    def map_price_variables_of_area(self):
        self.price_ranges = self.address.price.discounts
        self.weight_ranges = self.address.weight.charges
        self.delivery_charge = self.address.price.rate
        self.weight_increment_threshold = self.address.weight.weight_increment_threshold
        self.max_shipping_charge = self.address.weight.max_shipping_charge
        self.max_shippable_weight = self.address.max_shippable_weight or 0.0
        self.discount = self.address.discount_percentage


def update_areas(data):
    payload = json.loads(data.get('updates').to_json())
    if data.get("provinces"):
        update_all_areas_in_province(data.get("provinces"), payload)
    if data.get('cities'):
        update_all_areas_in_a_city(data['cities'], payload)
    if data.get('areas'):
        bulk_update_areas(payload, data.get('areas'))


def update_all_areas_in_a_city(cities, payload):
    update_dict = prepare_update_payload(payload)
    for city_id in cities:
        models.Area.objects(city=city_id).update(**update_dict)


def update_all_areas_in_province(provinces, payload):
    city_ids = []
    for province in provinces:
        cities = models.City.find_by_parent_id(province, payload.get('disabled'))
        for city in cities:
            city_ids.append(city.id)
    update_all_areas_in_a_city(city_ids, payload)


def disable_or_enable_province(province_id, disabled):
    models.Province.find_by_id_or_404(province_id)
    payload = {'disabled': disabled}
    models.City.objects(province=province_id).update(**payload)
    update_all_areas_in_province([province_id], payload)
    models.Province.objects(id=province_id).update(**payload)


def disable_or_enable_city(city_id, disabled):
    models.City.find_by_id_or_404(city_id)
    payload = {'disabled': disabled}
    models.Area.objects(city=city_id).update(**payload)
    models.City.objects(id=city_id).update(**payload)


def bulk_update_areas(payload, areas):
    update_dict = prepare_update_payload(payload)
    models.Area.objects(id__in=areas).update(**update_dict)
    return areas


def prepare_update_payload(payload):
    update_dict = {}
    price = payload.pop("price", None)
    weight = payload.pop('weight', None)
    if price:
        discounts = price.pop('discounts', None)
        if discounts:
            i = 0
            for discount in discounts:
                for key, value in discount.items():
                    update_dict[f"set__price__discounts__{i}__{key}"] = value
                i = i + 1
        for key, value in price.items():
            update_dict[f"set__price__{key}"] = value
    if weight:
        charges = weight.pop('charges', None)
        if charges:
            i = 0
            for charge in charges:
                for key, value in charge.items():
                    update_dict[f"set__weight__charges__{i}__{key}"] = value
                i = i + 1
        for key, value in weight.items():
            update_dict[f"set__weight__{key}"] = value
    for key, value in payload.items():
        update_dict[f"set__{key}"] = value
    print(update_dict)
    return update_dict
