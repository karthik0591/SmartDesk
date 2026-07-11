import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { SidebarComponent } from '../../shared/components/sidebar/sidebar.component';
import { HeaderComponent } from '../../shared/components/header/header.component';
import { StatusBadgeComponent } from '../../shared/components/status-badge/status-badge.component';
import { AuthService } from '../../core/services/auth.service';
import { TicketService } from '../../core/services/ticket.service';
import { DashboardService } from '../../core/services/dashboard.service';
import { User } from '../../core/models/user.model';
import { Ticket } from '../../core/models/ticket.model';
import { DashboardData } from '../../core/models/dashboard.model';
import { BaseChartDirective } from 'ng2-charts';
import { ChartConfiguration, ChartData, ChartType } from 'chart.js';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule, SidebarComponent, HeaderComponent, StatusBadgeComponent, BaseChartDirective],
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.css']
})
export class DashboardComponent implements OnInit {
  currentUser: User | null = null;
  loading = false;
  error = '';

  stats = {
    total: 0,
    open: 0,
    in_progress: 0,
    resolved: 0,
    closed: 0,
    critical: 0
  };

  recentTickets: Ticket[] = [];

  adminData: DashboardData | null = null;
  
  // Charts
  public pieChartOptions: ChartConfiguration['options'] = { responsive: true };
  public pieChartType: ChartType = 'pie';
  public categoryChartData: ChartData<'pie', number[], string | string[]> | undefined;
  
  public barChartOptions: ChartConfiguration['options'] = { responsive: true };
  public barChartType: ChartType = 'bar';
  public statusChartData: ChartData<'bar', number[], string | string[]> | undefined;

  constructor(
    private authService: AuthService,
    private ticketService: TicketService,
    private dashboardService: DashboardService
  ) {}

  ngOnInit(): void {
    this.authService.currentUser$.subscribe(user => {
      this.currentUser = user;
      if (this.currentUser) {
        this.loadDashboardData();
      }
    });
  }

  loadDashboardData(): void {
    this.loading = true;
    this.error = '';

    if (this.currentUser?.role === 'admin') {
      this.dashboardService.getAdminDashboard().subscribe({
        next: (data) => {
          this.adminData = data;
          this.setupCharts(data);
          this.loading = false;
        },
        error: () => {
          this.error = 'Failed to load admin dashboard data.';
          this.loading = false;
        }
      });
    } else {
      this.ticketService.getTickets({ page_size: '100' }).subscribe({
        next: (response) => {
          this.loading = false;
          const tickets = response.results;
          this.stats.total = response.count;
          this.stats.open = tickets.filter(t => t.status === 'open').length;
          this.stats.in_progress = tickets.filter(t => t.status === 'in_progress').length;
          this.stats.resolved = tickets.filter(t => t.status === 'resolved').length;
          this.stats.closed = tickets.filter(t => t.status === 'closed').length;
          this.stats.critical = tickets.filter(t => t.priority === 'critical').length;
          this.recentTickets = tickets.slice(0, 5);
        },
        error: () => {
          this.loading = false;
          this.error = 'Failed to load dashboard data. Please try again.';
        }
      });
    }
  }

  setupCharts(data: DashboardData) {
    this.categoryChartData = {
      labels: Object.keys(data.category_distribution),
      datasets: [{ data: Object.values(data.category_distribution) }]
    };
    
    this.statusChartData = {
      labels: Object.keys(data.status_distribution),
      datasets: [{ data: Object.values(data.status_distribution), label: 'Tickets' }]
    };
  }

  get greeting(): string {
    const hour = new Date().getHours();
    if (hour < 12) return 'Good morning';
    if (hour < 18) return 'Good afternoon';
    return 'Good evening';
  }

  get userName(): string {
    if (this.currentUser?.first_name) {
      return this.currentUser.first_name;
    }
    return this.currentUser?.username || '';
  }
}
