from rest_framework.routers import DefaultRouter
from .views import (
    BranchViewSet, SpecViewSet, EmployeeViewSet,
    ServisViewSet, UserViewSet,
    AppointmentViewSet, HistoryViewSet
)

router = DefaultRouter()

router.register(r'branches', BranchViewSet)
router.register(r'specs', SpecViewSet)
router.register(r'employees', EmployeeViewSet)
router.register(r'servises', ServisViewSet)
router.register(r'users', UserViewSet)
router.register(r'appointments', AppointmentViewSet)
router.register(r'history', HistoryViewSet)

urlpatterns = router.urls
