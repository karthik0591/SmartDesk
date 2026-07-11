from rest_framework import viewsets, generics, status, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.contrib.auth import get_user_model
from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend

from .models import Category, Ticket, TicketResolution, Asset, SLA, SLABreachLog
from .serializers import (
    UserSerializer, RegisterSerializer, CategorySerializer, AssetSerializer,
    TicketListSerializer, TicketDetailSerializer,
    TicketCreateSerializer, TicketUpdateSerializer,
    ResolveTicketSerializer,
)
from .permissions import IsAdmin, IsAdminOrAgent, IsTicketOwnerOrAssignedOrAdmin
from .filters import TicketFilter

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """Admin-only user registration."""
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def current_user(request):
    """Return the currently authenticated user's profile."""
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated, IsAdminOrAgent])
def list_agents(request):
    """Return a list of all agents (for assignment dropdowns)."""
    agents = User.objects.filter(role__in=['agent', 'admin'])
    serializer = UserSerializer(agents, many=True)
    return Response(serializer.data)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), IsAdmin()]


class TicketViewSet(viewsets.ModelViewSet):
    filterset_class = TicketFilter
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'updated_at', 'priority', 'status']

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Ticket.objects.none()
            
        user = self.request.user
        if not user.is_authenticated:
            return Ticket.objects.none()
            
        if user.role == 'admin':
            return Ticket.objects.all()
        elif user.role == 'agent':
            # Agents see tickets assigned to them + unassigned tickets
            return Ticket.objects.filter(
                Q(assigned_to=user) | Q(assigned_to__isnull=True)
            )
        else:  # employee
            return Ticket.objects.filter(created_by=user)

    def get_serializer_class(self):
        if self.action == 'list':
            return TicketListSerializer
        elif self.action == 'create':
            return TicketCreateSerializer
        elif self.action in ('update', 'partial_update'):
            return TicketUpdateSerializer
        return TicketDetailSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.IsAuthenticated()]
        elif self.action in ('update', 'partial_update'):
            return [permissions.IsAuthenticated(), IsAdminOrAgent()]
        elif self.action == 'destroy':
            return [permissions.IsAuthenticated(), IsAdmin()]
        elif self.action in ('retrieve',):
            return [permissions.IsAuthenticated(), IsTicketOwnerOrAssignedOrAdmin()]
        return [permissions.IsAuthenticated()]

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated, IsAdminOrAgent])
    def resolve(self, request, pk=None):
        ticket = self.get_object()
        if hasattr(ticket, 'resolution'):
            return Response(
                {'detail': 'This ticket already has a resolution.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        serializer = ResolveTicketSerializer(
            data=request.data,
            context={'ticket': ticket, 'request': request}
        )
        serializer.is_valid(raise_exception=True)
        resolution = serializer.save()
        from .serializers import TicketResolutionSerializer
        return Response(TicketResolutionSerializer(resolution).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'], permission_classes=[permissions.IsAuthenticated, IsAdminOrAgent])
    def similar_tickets(self, request, pk=None):
        ticket = self.get_object()
        from .services import TicketSimilarityService
        from .serializers import SimilarTicketSerializer
        
        similar = TicketSimilarityService.get_similar_tickets(ticket)
        serializer = SimilarTicketSerializer(similar, many=True)
        return Response(serializer.data)

class AssetViewSet(viewsets.ModelViewSet):
    queryset = Asset.objects.all()
    serializer_class = AssetSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsAdmin()]
        return [permissions.IsAuthenticated()]

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated, IsAdmin])
def admin_dashboard(request):
    from django.db.models import Count
    from django.utils import timezone
    
    today = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    total_tickets = Ticket.objects.count()
    open_tickets = Ticket.objects.filter(status__in=['open', 'in_progress']).count()
    resolved_today = Ticket.objects.filter(status='resolved', updated_at__gte=today).count()
    
    # Category distribution
    categories = Ticket.objects.values('category__name').annotate(count=Count('id'))
    category_data = {c['category__name'] or 'Uncategorized': c['count'] for c in categories}
    
    # Status distribution
    statuses = Ticket.objects.values('status').annotate(count=Count('id'))
    status_data = {s['status']: s['count'] for s in statuses}
    
    # Recent SLA breaches
    recent_breaches = SLABreachLog.objects.select_related('ticket', 'sla').order_by('-breached_at')[:10]
    breaches_data = [
        {
            'ticket_id': b.ticket.id,
            'ticket_title': b.ticket.title,
            'breach_type': b.get_breach_type_display(),
            'priority': b.sla.priority,
            'breached_at': b.breached_at,
        } for b in recent_breaches
    ]
    
    return Response({
        'metrics': {
            'total_tickets': total_tickets,
            'open_tickets': open_tickets,
            'resolved_today': resolved_today,
        },
        'category_distribution': category_data,
        'status_distribution': status_data,
        'recent_breaches': breaches_data,
    })

