import django_filters
from .models import Ticket


class TicketFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name='status', lookup_expr='exact')
    priority = django_filters.CharFilter(field_name='priority', lookup_expr='exact')
    category = django_filters.UUIDFilter(field_name='category__id')
    category_name = django_filters.CharFilter(field_name='category__name', lookup_expr='iexact')
    created_after = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_before = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = Ticket
        fields = ['status', 'priority', 'category', 'category_name', 'created_after', 'created_before']
