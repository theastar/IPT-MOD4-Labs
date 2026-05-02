from django.db import models
from django.contrib.auth.models import User

class SecurePayment(models.Model):
    # Link to the user who owns the payment info
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # Store the encrypted string
    card_number_encrypted = models.TextField()
    
    card_last_four = models.CharField(max_length=4)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment Method for {self.owner.username}"