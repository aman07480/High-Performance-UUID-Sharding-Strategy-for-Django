# products/models.py
import uuid
from django.db import models
from django.conf import settings
from .router import db_alias_for_uuid

class ShardedManager(models.Manager):
    def using_shard_for_uuid(self, uuid_value):
        alias = db_alias_for_uuid(uuid_value)
        return super().using(alias)

    def create(self, **kwargs):
        # ensure id exists and choose DB accordingly
        if 'id' not in kwargs:
            kwargs['id'] = uuid.uuid4()
        alias = db_alias_for_uuid(kwargs['id'])
        return super().using(alias).create(**kwargs)

class Product(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    price = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    # flag for router to know this model is sharded
    use_sharding = True

    objects = ShardedManager()
