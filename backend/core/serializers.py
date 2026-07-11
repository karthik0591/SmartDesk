from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Category, Asset, Ticket, TicketResolution, SLA, SLABreachLog

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'department', 'phone']
        read_only_fields = ['id', 'username', 'role']


class UserMinimalSerializer(serializers.ModelSerializer):
    """Minimal user info for nested representations."""

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'role']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'first_name', 'last_name', 'role', 'department', 'phone']
        read_only_fields = ['id']

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description']

class AssetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asset
        fields = ['id', 'name', 'asset_type', 'serial_number', 'status', 'assigned_to', 'purchase_date', 'notes']

class SLABreachLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = SLABreachLog
        fields = ['id', 'ticket', 'sla', 'breach_type', 'breached_at', 'expected_by']


class TicketResolutionSerializer(serializers.ModelSerializer):
    resolved_by = UserMinimalSerializer(read_only=True)

    class Meta:
        model = TicketResolution
        fields = ['id', 'resolved_by', 'resolution_notes', 'resolved_at']
        read_only_fields = ['id', 'resolved_by', 'resolved_at']


class TicketListSerializer(serializers.ModelSerializer):
    created_by = UserMinimalSerializer(read_only=True)
    assigned_to = UserMinimalSerializer(read_only=True)
    category = CategorySerializer(read_only=True)

    class Meta:
        model = Ticket
        fields = [
            'id', 'title', 'status', 'priority', 'category',
            'created_by', 'assigned_to', 'predicted_category',
            'predicted_priority', 'prediction_confidence',
            'created_at', 'updated_at'
        ]


class TicketDetailSerializer(serializers.ModelSerializer):
    created_by = UserMinimalSerializer(read_only=True)
    assigned_to = UserMinimalSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    resolution = TicketResolutionSerializer(read_only=True)

    class Meta:
        model = Ticket
        fields = [
            'id', 'title', 'description', 'status', 'priority', 'category',
            'created_by', 'assigned_to', 'asset', 'predicted_category',
            'predicted_priority', 'prediction_confidence',
            'resolution', 'created_at', 'updated_at'
        ]


class TicketCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['id', 'title', 'description', 'priority', 'category', 'asset']
        read_only_fields = ['id']

    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class TicketUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['status', 'priority', 'category', 'assigned_to']

    def validate_assigned_to(self, value):
        """Ensure assigned_to is an agent or admin, not an employee."""
        if value is not None and value.role not in ('agent', 'admin'):
            raise serializers.ValidationError(
                'Tickets can only be assigned to users with agent or admin roles.'
            )
        return value


class ResolveTicketSerializer(serializers.Serializer):
    resolution_notes = serializers.CharField(min_length=10)

    def create(self, validated_data):
        ticket = self.context['ticket']
        user = self.context['request'].user
        ticket.status = 'resolved'
        ticket.save()
        resolution = TicketResolution.objects.create(
            ticket=ticket,
            resolved_by=user,
            resolution_notes=validated_data['resolution_notes']
        )
        return resolution

class SimilarTicketSerializer(serializers.Serializer):
    id = serializers.UUIDField(source='ticket.id')
    title = serializers.CharField(source='ticket.title')
    similarity_score = serializers.FloatField()
    resolution_notes = serializers.CharField()

