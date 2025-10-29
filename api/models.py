import mongoengine as me


class Province(me.Document):
    name = me.StringField(max_length=120)
    disabled = me.BooleanField(default=False)

    @classmethod
    def find_by_id_or_404(cls, province_id):
        province = cls.objects(id=province_id).first()
        if province:
            return province
        else:
            return {}

    @classmethod
    def get_all_provinces(cls, disabled):
        if disabled:
            provinces = cls.objects()
        else:
            provinces = cls.objects.filter(disabled=False)
        if provinces:
            return provinces
        else:
            return {}


class City(me.Document):
    name = me.StringField(max_length=120)
    disabled = me.BooleanField(default=False)
    province = me.ReferenceField("Province")

    @classmethod
    def find_by_id_or_404(cls, city_id):
        city = cls.objects(id=city_id).first()
        if city:
            return city
        else:
            return {}

    @classmethod
    def find_by_parent_id(cls, province_id, disabled=None):
        if disabled:
            city = cls.objects(province=province_id)
        else:
            city = cls.objects(province=province_id, disabled=False)
        if city:
            return city
        else:
            return {}

    @classmethod
    def get_all_cities(cls, disabled=None):
        if disabled:
            cities = cls.objects()
        else:
            cities = cls.objects.filter()
        if cities:
            return cities
        else:
            return {}


class Discount(me.EmbeddedDocument):
    min = me.FloatField()
    max = me.FloatField()
    discount_amt = me.FloatField()


class Charge(me.EmbeddedDocument):
    unit = me.StringField(default='kgs')
    inc_factor = me.FloatField()
    rate = me.FloatField()
    min = me.FloatField()
    max = me.FloatField()


class Price(me.EmbeddedDocument):
    rate = me.FloatField()
    discounts = me.ListField(me.EmbeddedDocumentField(Discount))


class Weight(me.EmbeddedDocument):
    charges = me.ListField(me.EmbeddedDocumentField(Charge))
    max_shipping_charge = me.FloatField()
    weight_increment_threshold = me.FloatField()


class Area(me.Document):
    name = me.StringField(max_length=120)
    disabled = me.BooleanField(default=False)
    price = me.EmbeddedDocumentField(Price)
    weight = me.EmbeddedDocumentField(Weight)
    discount_percentage = me.FloatField()
    max_shippable_weight = me.FloatField()
    city = me.ReferenceField("City")

    @classmethod
    def find_by_id_or_404(cls, area_id):
        area = cls.objects(id=area_id).first()
        if area:
            return area
        else:
            return {}

    @classmethod
    def find_by_parent_id(cls, city_id, disabled=None):
        if disabled:
            area = cls.objects(city=city_id)
        else:
            area = cls.objects(city=city_id, disabled=False)
        if area:
            return area
        else:
            return {}

    @classmethod
    def get_all_areas(cls, disabled):
        if disabled:
            area = cls.objects()
        else:
            area = cls.objects(disabled=False)
        if area:
            return area
        else:
            return {}


class Smoke(me.Document):
    name = me.StringField(max_length=120)
    brand = me.StringField()

    @classmethod
    def get_all(cls):
        return cls.objects().to_json()
