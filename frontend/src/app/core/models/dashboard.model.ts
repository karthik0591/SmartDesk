export interface DashboardMetrics {
  total_tickets: number;
  open_tickets: number;
  resolved_today: number;
}

export interface RecentBreach {
  ticket_id: string;
  ticket_title: string;
  breach_type: string;
  priority: string;
  breached_at: string;
}

export interface DashboardData {
  metrics: DashboardMetrics;
  category_distribution: Record<string, number>;
  status_distribution: Record<string, number>;
  recent_breaches: RecentBreach[];
}
