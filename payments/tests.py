from rest_framework.test import APITestCase
from django.urls import reverse
from django.contrib.auth.models import User
from payments.models import SecurePayment
from payments.utils import decrypt_data
import time

class SecurityLabTests(APITestCase):
    def setUp(self):
        # Create a test user for auth
        self.user = User.objects.create_user(username='testuser', password='TestPassword123!')
        
    def test_1_access_without_authentication(self):
        """Test: Access without authentication (Part E)"""
        print("\n--- Testing: Access without authentication ---")
        url = reverse('payment_process')
        # Try without credentials
        response = self.client.post(url, {"card_number": "1234-5678-9012-3456"})
        print(f"Response status (Expected 401): {response.status_code}")
        self.assertEqual(response.status_code, 401)
        print("Success: Unauthenticated access was blocked.")
        
    def test_2_rate_limiting_enforcement(self):
        """Test: Excessive API requests (Part E & C)"""
        print("\n--- Testing: Excessive API requests (Rate Limiting) ---")
        url = reverse('secure_login')
        
        # Send 6 rapid requests (limit is 5/m)
        statuses = []
        for i in range(6):
            response = self.client.post(url, {"username": "wronguser", "password": "wrongpassword"})
            statuses.append(response.status_code)
            
        print(f"Response statuses for 6 requests: {statuses}")
        # The first 5 should be 401 (Unauthorized due to bad credentials), the 6th should be 429 (Too Many Requests)
        self.assertEqual(statuses[5], 429)
        print("Success: Rate limiting blocked the 6th request.")

    def test_3_encrypted_data_stored_in_db(self):
        """Test: Encrypted data stored in DB (Part B & E)"""
        print("\n--- Testing: Encrypted data stored in DB ---")
        # Authenticate first using DRF's force_authenticate
        self.client.force_authenticate(user=self.user)
        
        url = reverse('payment_process')
        test_card = "4111-1111-1111-1111"
        
        # Post the plain card number
        response = self.client.post(url, {"card_number": test_card})
        self.assertEqual(response.status_code, 201)
        
        # Fetch it from DB
        payment_record = SecurePayment.objects.get(owner=self.user)
        
        # Verify DB doesn't store plain text
        print(f"Stored encrypted card data: {payment_record.card_number_encrypted}")
        print(f"Stored last four digits: {payment_record.card_last_four}")
        
        self.assertNotEqual(payment_record.card_number_encrypted, test_card)
        self.assertEqual(payment_record.card_last_four, "1111")
        
        # Verify it can be decrypted
        decrypted = decrypt_data(payment_record.card_number_encrypted)
        self.assertEqual(decrypted, test_card)
        print("Success: Data is encrypted in the database.")
        
    def test_4_secure_password_hashing(self):
        """Test: Secure password hashing (Part A)"""
        print("\n--- Testing: Secure password hashing ---")
        # Ensure password is not stored in plaintext and uses argon2 or pbkdf2
        print(f"Stored hashed password: {self.user.password}")
        self.assertNotEqual(self.user.password, 'TestPassword123!')
        self.assertTrue(self.user.password.startswith('argon2') or self.user.password.startswith('pbkdf2'))
        print("Success: Password securely hashed.")
