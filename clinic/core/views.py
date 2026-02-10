from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.response import Response
from django.db import transaction

from .models import Branch, Spec, Employee, Servis, User, Appointment, History
from .serializers import (
    BranchSerializer, SpecSerializer, EmployeeSerializer,
    ServisSerializer, UserSerializer,
    AppointmentSerializer, HistorySerializer
)


class BranchViewSet(viewsets.ModelViewSet):
    queryset = Branch.objects.all()
    serializer_class = BranchSerializer


class SpecViewSet(viewsets.ModelViewSet):
    queryset = Spec.objects.all()
    serializer_class = SpecSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer


class ServisViewSet(viewsets.ModelViewSet):
    queryset = Servis.objects.all()
    serializer_class = ServisSerializer


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer



class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer

    def create(self, request, *args, **kwargs):
        employee_id = request.data.get("employee")
        date = request.data.get("date")
        time = request.data.get("time")

        # 🔎 Проверка: занято ли это время у врача
        exists = Appointment.objects.filter(
            employee_id=employee_id,
            date=date,
            time=time,
            status__in=["pending", "confirmed"]
        ).exists()

        if exists:
            return Response(
                {"error": "Это время уже занято. Выберите другое время."},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            response = super().create(request, *args, **kwargs)

            # Берём только что созданный объект
            appointment = Appointment.objects.get(pk=response.data["id"])

            # Создаём History, если статус уже "confirmed"
            if appointment.status == "confirmed":
                History.objects.create(
                    user=appointment.user,
                    employee=appointment.employee,
                    servis=appointment.servis,
                    branch=appointment.branch,
                    date=appointment.date,
                    time=appointment.time,
                )

        return response

    def update(self, request, *args, **kwargs):
        """
        Если статус меняется на confirmed — создаём запись в History
        """
        with transaction.atomic():

            appointment = self.get_object()
            old_status = appointment.status

            # Сохраняем изменения
            response = super().update(request, *args, **kwargs)

            # Обновляем объект после сохранения
            appointment.refresh_from_db()

            # Создаём History только если статус изменился на "confirmed"
            if old_status != "confirmed" and appointment.status == "confirmed":
                History.objects.create(
                    user=appointment.user,
                    employee=appointment.employee,
                    servis=appointment.servis,
                    branch=appointment.branch,
                    date=appointment.date,
                    time=appointment.time,
                )

        return response


class HistoryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    История:
    - только GET
    - нельзя создавать, менять, удалять
    - навсегда хранится в базе
    """
    queryset = History.objects.all()
    serializer_class = HistorySerializer
