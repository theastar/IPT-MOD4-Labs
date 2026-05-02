import logging
from django.contrib.auth import authenticate
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import generics, status
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator

from .models import SecurePayment
from .serializers import SecurePaymentSerializer

# Part D: Secure Logging — uses the 'payments' logger configured in settings.py
logger = logging.getLogger('payments')


# Part C: Rate Limiting — max 5 login attempts per minute per IP
# NOTE: @api_view must wrap the function FIRST (innermost), then @ratelimit on top.
@api_view(['POST'])
@permission_classes([AllowAny])
def secure_login(request):
    """
    Part C + D: Rate-limited login endpoint with secure logging.
    Blocks after 5 failed attempts per minute from the same IP.
    """
    # django-ratelimit check (works with DRF by checking the flag manually)
    from django_ratelimit.core import is_ratelimited
    limited = is_ratelimited(
        request,
        group='secure_login',
        key='ip',
        rate='5/m',
        method='POST',
        increment=True,
    )
    if limited:
        logger.warning(
            f"Rate limit exceeded for IP: {request.META.get('REMOTE_ADDR')}"
        )
        return Response(
            {"error": "Too many login attempts. Please wait before trying again."},
            status=status.HTTP_429_TOO_MANY_REQUESTS,
        )

    username = request.data.get('username')
    password = request.data.get('password')

    if not username or not password:
        return Response(
            {"error": "Username and password are required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = authenticate(request, username=username, password=password)

    if user is not None:
        logger.info(f"Successful login for user: {username}")
        return Response({"message": "Login successful!"}, status=status.HTTP_200_OK)
    else:
        # Part D: Log every failed attempt as a security warning
        logger.warning(
            f"Failed login attempt for username: '{username}' "
            f"from IP: {request.META.get('REMOTE_ADDR')}"
        )
        return Response(
            {"error": "Invalid credentials"},
            status=status.HTTP_401_UNAUTHORIZED,
        )


# Part B: Data Encryption — stores AES-encrypted card number in the DB
class PaymentCreateView(generics.CreateAPIView):
    """
    Part B: Accepts a plain-text card number, encrypts it with Fernet (AES),
    and stores only the encrypted value + last-4 digits in the database.
    Requires a valid JWT token (IsAuthenticated).
    """
    queryset = SecurePayment.objects.all()
    serializer_class = SecurePaymentSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        # The serializer's create() handles encryption via utils.encrypt_data()
        instance = serializer.save()
        logger.warning(
            f"New encrypted payment record saved (id={instance.id}) "
            f"for user: {instance.owner.username}"
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_payments(request):
    """
    Part E: Security Testing helper — lists the current user's payment records.
    Returns encrypted token (never plain card number) to demonstrate stored encryption.
    """
    payments = SecurePayment.objects.filter(owner=request.user)
    serializer = SecurePaymentSerializer(payments, many=True, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)