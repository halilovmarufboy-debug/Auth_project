from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from apps.access.permissions import require_authenticated, check_permission

MOCK_PRODUCTS = [
    {'id': 1, 'name': 'Laptop Pro 15', 'price': 1499.00, 'owner_id': 2},
    {'id': 2, 'name': 'Wireless Mouse', 'price': 29.99, 'owner_id': 3},
    {'id': 3, 'name': 'Mechanical Keyboard', 'price': 89.00, 'owner_id': 2},
]

MOCK_STORES = [
    {'id': 1, 'name': 'Tech Hub', 'city': 'Moscow', 'owner_id': 2},
    {'id': 2, 'name': 'Gadget World', 'city': 'Saint Petersburg', 'owner_id': 3},
]

MOCK_ORDERS = [
    {'id': 1, 'product_id': 1, 'quantity': 2, 'status': 'pending', 'owner_id': 4},
    {'id': 2, 'product_id': 3, 'quantity': 1, 'status': 'shipped', 'owner_id': 5},
    {'id': 3, 'product_id': 2, 'quantity': 5, 'status': 'delivered', 'owner_id': 4},
]


def _filter_owned(items, user):
    return [i for i in items if i.get('owner_id') == user.id]


class ProductListView(APIView):
    ELEMENT = 'products'

    def get(self, request):
        err = require_authenticated(request)
        if err:
            return err

        if check_permission(request.user, self.ELEMENT, 'read_all'):
            return Response(MOCK_PRODUCTS)
        if check_permission(request.user, self.ELEMENT, 'read'):
            return Response(_filter_owned(MOCK_PRODUCTS, request.user))

        return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

    def post(self, request):
        err = require_authenticated(request)
        if err:
            return err

        if not check_permission(request.user, self.ELEMENT, 'create'):
            return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

        new_item = {
            'id': len(MOCK_PRODUCTS) + 1,
            'owner_id': request.user.id,
            **request.data,
        }
        MOCK_PRODUCTS.append(new_item)
        return Response(new_item, status=status.HTTP_201_CREATED)


class ProductDetailView(APIView):
    ELEMENT = 'products'

    def _get(self, pk):
        for p in MOCK_PRODUCTS:
            if p['id'] == pk:
                return p
        return None

    def get(self, request, pk):
        err = require_authenticated(request)
        if err:
            return err

        product = self._get(pk)
        if not product:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        owns = product.get('owner_id') == request.user.id
        if check_permission(request.user, self.ELEMENT, 'read_all'):
            return Response(product)
        if check_permission(request.user, self.ELEMENT, 'read') and owns:
            return Response(product)

        return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

    def patch(self, request, pk):
        err = require_authenticated(request)
        if err:
            return err

        product = self._get(pk)
        if not product:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        owns = product.get('owner_id') == request.user.id
        can_update_all = check_permission(request.user, self.ELEMENT, 'update_all')
        can_update_own = check_permission(request.user, self.ELEMENT, 'update') and owns

        if not (can_update_all or can_update_own):
            return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

        product.update(request.data)
        return Response(product)

    def delete(self, request, pk):
        err = require_authenticated(request)
        if err:
            return err

        product = self._get(pk)
        if not product:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        owns = product.get('owner_id') == request.user.id
        can_delete_all = check_permission(request.user, self.ELEMENT, 'delete_all')
        can_delete_own = check_permission(request.user, self.ELEMENT, 'delete') and owns

        if not (can_delete_all or can_delete_own):
            return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

        MOCK_PRODUCTS.remove(product)
        return Response(status=status.HTTP_204_NO_CONTENT)


class StoreListView(APIView):
    ELEMENT = 'stores'

    def get(self, request):
        err = require_authenticated(request)
        if err:
            return err

        if check_permission(request.user, self.ELEMENT, 'read_all'):
            return Response(MOCK_STORES)
        if check_permission(request.user, self.ELEMENT, 'read'):
            return Response(_filter_owned(MOCK_STORES, request.user))

        return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)


class OrderListView(APIView):
    ELEMENT = 'orders'

    def get(self, request):
        err = require_authenticated(request)
        if err:
            return err

        if check_permission(request.user, self.ELEMENT, 'read_all'):
            return Response(MOCK_ORDERS)
        if check_permission(request.user, self.ELEMENT, 'read'):
            return Response(_filter_owned(MOCK_ORDERS, request.user))

        return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

    def post(self, request):
        err = require_authenticated(request)
        if err:
            return err

        if not check_permission(request.user, self.ELEMENT, 'create'):
            return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

        new_order = {
            'id': len(MOCK_ORDERS) + 1,
            'owner_id': request.user.id,
            'status': 'pending',
            **request.data,
        }
        MOCK_ORDERS.append(new_order)
        return Response(new_order, status=status.HTTP_201_CREATED)
