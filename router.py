# shard/router.py
import hashlib
from django.conf import settings

def _shard_for_uuid(uuid_obj):
    """Compute shard index deterministically from UUID (uuid.UUID instance)."""
    # Use SHA1 for even distribution on uuid bits
    h = hashlib.sha1(uuid_obj.bytes).hexdigest()
    num = int(h, 16)
    return num % getattr(settings, "NUM_SHARDS", 1)

def db_alias_for_uuid(uuid_obj):
    idx = _shard_for_uuid(uuid_obj)
    if idx == 0:
        return 'default'
    return f'shard_{idx}'

class ShardRouter:
    """
    Database router that sends read/write for models with attribute `use_sharding = True`
    to the proper shard based on object's pk UUID (or instance attribute 'id').
    """

    def db_for_read(self, model, **hints):
        # if hint provides 'uuid' or instance pk, route accordingly
        instance = hints.get('instance')
        uuid_value = hints.get('uuid') or (getattr(instance, 'id', None) if instance else None)
        if getattr(model, 'use_sharding', False) and uuid_value:
            return db_alias_for_uuid(uuid_value)
        # default
        return None

    def db_for_write(self, model, **hints):
        instance = hints.get('instance')
        uuid_value = hints.get('uuid') or (getattr(instance, 'id', None) if instance else None)
        if getattr(model, 'use_sharding', False):
            # If we have uuid, route to matching shard. If not (object not created yet),
            # Django will use default -> we'll ensure create flow picks correct DB via manager.
            if uuid_value:
                return db_alias_for_uuid(uuid_value)
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        Ensure migrations run on all shards (or selected ones). For simplicity,
        run migrations on all DBs so each shard has same schema.
        """
        # allow migrations on all defined databases
        return True
