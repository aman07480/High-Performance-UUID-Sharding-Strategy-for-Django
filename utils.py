# products/utils.py
from .models import Product

def get_product_by_id(product_id):
    # product_id is UUID instance or str
    import uuid as _uuid
    if isinstance(product_id, str):
        product_id = _uuid.UUID(product_id)
    # Use manager to get using appropriate shard
    qs = Product.objects.using_shard_for_uuid(product_id).filter(id=product_id)
    return qs.first()
