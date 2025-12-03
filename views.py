# products/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Product
from .serializers import ProductSerializer

class ProductCreateView(APIView):
    def post(self, request):
        # create via manager -> will route to proper shard
        data = request.data.copy()
        product = Product.objects.create(**data)
        serializer = ProductSerializer(product)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class ProductDetailView(APIView):
    def get(self, request, pk):
        p = Product.objects.using_shard_for_uuid(pk).filter(id=pk).first()
        if not p:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(ProductSerializer(p).data)
