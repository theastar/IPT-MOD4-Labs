from rest_framework import serializers
from .models import SecurePayment
from .utils import encrypt_data

class SecurePaymentSerializer(serializers.ModelSerializer):
    # Define 'card_number' as write-only so it's never sent back in plain text
    card_number = serializers.CharField(write_only=True)

    class Meta:
        model = SecurePayment
        fields = ['id', 'owner', 'card_number', 'card_last_four', 'created_at']
        read_only_fields = ['owner', 'card_last_four']

    def create(self, validated_data):
        card_no = validated_data.pop('card_number')
        
        # 1. Encrypt the full number
        validated_data['card_number_encrypted'] = encrypt_data(card_no)
        
        # 2. Store only the last 4 digits for reference
        validated_data['card_last_four'] = card_no[-4:]
        
        # 3. Set the owner to the current user
        validated_data['owner'] = self.context['request'].user
        
        return super().create(validated_data)