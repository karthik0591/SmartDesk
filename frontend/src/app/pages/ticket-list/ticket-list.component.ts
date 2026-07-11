import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { SidebarComponent } from '../../shared/components/sidebar/sidebar.component';
import { HeaderComponent } from '../../shared/components/header/header.component';
import { StatusBadgeComponent } from '../../shared/components/status-badge/status-badge.component';
import { TicketService } from '../../core/services/ticket.service';
import { Ticket, PaginatedResponse } from '../../core/models/ticket.model';

@Component({
  selector: 'app-ticket-list',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule, SidebarComponent, HeaderComponent, StatusBadgeComponent],
  templateUrl: './ticket-list.component.html',
  styleUrls: ['./ticket-list.component.css']
})
export class TicketListComponent implements OnInit {
  tickets: Ticket[] = [];
  loading = false;
  error = '';
  totalCount = 0;
  hasNext = false;
  hasPrevious = false;
  currentPage = 1;

  // Filters
  statusFilter = '';
  priorityFilter = '';

  constructor(private ticketService: TicketService) {}

  ngOnInit(): void {
    this.loadTickets();
  }

  loadTickets(): void {
    this.loading = true;
    this.error = '';

    const filters: Record<string, string> = {
      page: this.currentPage.toString()
    };
    if (this.statusFilter) filters['status'] = this.statusFilter;
    if (this.priorityFilter) filters['priority'] = this.priorityFilter;

    this.ticketService.getTickets(filters).subscribe({
      next: (response: PaginatedResponse<Ticket>) => {
        this.loading = false;
        this.tickets = response.results;
        this.totalCount = response.count;
        this.hasNext = !!response.next;
        this.hasPrevious = !!response.previous;
      },
      error: () => {
        this.loading = false;
        this.error = 'Failed to load tickets. Please try again.';
      }
    });
  }

  applyFilters(): void {
    this.currentPage = 1;
    this.loadTickets();
  }

  clearFilters(): void {
    this.statusFilter = '';
    this.priorityFilter = '';
    this.currentPage = 1;
    this.loadTickets();
  }

  nextPage(): void {
    if (this.hasNext) {
      this.currentPage++;
      this.loadTickets();
    }
  }

  previousPage(): void {
    if (this.hasPrevious) {
      this.currentPage--;
      this.loadTickets();
    }
  }
}
