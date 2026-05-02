from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated, IsAdminUser, BasePermission
from .models import StudentRecord
from .serializers import StudentRecordSerializer

class IsAdminOrFaculty(BasePermission):
    def has_permission(self, request, view):
        # Checks if user is in Admin or Faculty group
        return request.user.groups.filter(name__in=['Admin', 'Faculty']).exists()

class StudentRecordViewSet(viewsets.ModelViewSet):
    queryset = StudentRecord.objects.all()
    serializer_class = StudentRecordSerializer

    def get_permissions(self):
        if self.action in ['create', 'destroy']:
            permission_classes = [IsAdminUser] # Admin only
        elif self.action in ['update', 'partial_update']:
            permission_classes = [IsAdminOrFaculty] # Admin/Faculty
        else:
            permission_classes = [IsAuthenticated] # Students can view[cite: 1]
        return [permission() for permission in permission_classes]