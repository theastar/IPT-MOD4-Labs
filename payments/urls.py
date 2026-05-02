from django.urls import path
from .views import secure_login, PaymentCreateView, list_payments

urlpatterns = [
    # Part C + D: Rate-limited login with security logging
    path('login/', secure_login, name='secure_login'),

    # Part B: Encrypted payment storage
    path('process/', PaymentCreateView.as_view(), name='payment_process'),

    # Part E: View stored (encrypted) payment records
    path('my-payments/', list_payments, name='list_payments'),
]