from rest_framework import routers
from .views import HistoryOrderViewSet, OrderViewSet, ProductViewSet, TableViewSet

router = routers.DefaultRouter()
router.register(r'tables', TableViewSet)
router.register(r'orders', OrderViewSet)
router.register(r'products', ProductViewSet)
router.register(r'history', HistoryOrderViewSet)

urlpatterns = router.urls
