import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { SidebarComponent } from '../../shared/components/sidebar/sidebar.component';
import { HeaderComponent } from '../../shared/components/header/header.component';
import { StatusBadgeComponent } from '../../shared/components/status-badge/status-badge.component';
import { TicketService } from '../../core/services/ticket.service';
import { CategoryService } from '../../core/services/category.service';
import { AuthService } from '../../core/services/auth.service';
import { Ticket, Category, TicketUpdate, SimilarTicket } from '../../core/models/ticket.model';
import { User } from '../../core/models/user.model';
import { environment } from '../../../environments/environment';

@Component({
  selector: 'app-ticket-detail',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule, SidebarComponent, HeaderComponent, StatusBadgeComponent],
  templateUrl: './ticket-detail.component.html',
  styleUrls: ['./ticket-detail.component.css']
})
export class TicketDetailComponent implements OnInit {
  ticket: Ticket | null = null;
  loading = false;
  error = '';
  currentUser: User | null = null;
  similarTickets: SimilarTicket[] = [];

  // Management form
  updateStatus = '';
  updatePriority = '';
  updateAssignee = '';
  agents: User[] = [];
  categories: Category[] = [];
  updating = false;

  // Resolution
  resolutionNotes = '';
  resolving = false;

  // Toast
  showToast = false;
  toastMessage = '';
  toastType: 'success' | 'error' = 'success';

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private ticketService: TicketService,
    private categoryService: CategoryService,
    private authService: AuthService,
    private http: HttpClient
  ) {}

  ngOnInit(): void {
    this.authService.currentUser$.subscribe(user => {
      this.currentUser = user;
    });

    const id = this.route.snapshot.paramMap.get('id');
    if (id) {
      this.loadTicket(id);
      this.loadAgents();
      this.loadCategories();
    }
  }

  loadTicket(id: string): void {
    this.loading = true;
    this.error = '';

    this.ticketService.getTicket(id).subscribe({
      next: (ticket) => {
        this.loading = false;
        this.ticket = ticket;
        this.updateStatus = ticket.status;
        this.updatePriority = ticket.priority;
        this.updateAssignee = ticket.assigned_to?.id || '';
        
        if (this.canManage) {
          this.loadSimilarTickets(id);
        }
      },
      error: () => {
        this.loading = false;
        this.error = 'Failed to load ticket details.';
      }
    });
  }

  loadAgents(): void {
    this.http.get<User[]>(`${environment.apiUrl}/users/agents/`).subscribe({
      next: (agents) => this.agents = agents,
      error: () => {} // Non-critical
    });
  }

  loadCategories(): void {
    this.categoryService.getCategories().subscribe({
      next: (cats) => this.categories = cats,
      error: () => {}
    });
  }

  loadSimilarTickets(id: string): void {
    this.ticketService.getSimilarTickets(id).subscribe({
      next: (tickets) => this.similarTickets = tickets,
      error: () => {}
    });
  }

  applySuggestion(notes: string): void {
    this.resolutionNotes = notes;
    this.showToastMsg('Suggestion copied to resolution notes.', 'success');
  }

  get canManage(): boolean {
    return this.currentUser?.role === 'agent' || this.currentUser?.role === 'admin';
  }

  updateTicket(): void {
    if (!this.ticket) return;

    this.updating = true;
    const update: TicketUpdate = {};
    if (this.updateStatus !== this.ticket.status) update.status = this.updateStatus;
    if (this.updatePriority !== this.ticket.priority) update.priority = this.updatePriority;
    if (this.updateAssignee !== (this.ticket.assigned_to?.id || '')) {
      update.assigned_to = this.updateAssignee || undefined;
    }

    if (Object.keys(update).length === 0) {
      this.updating = false;
      return;
    }

    this.ticketService.updateTicket(this.ticket.id, update).subscribe({
      next: (updatedTicket) => {
        this.updating = false;
        this.ticket = updatedTicket;
        this.showToastMsg('Ticket updated successfully!', 'success');
      },
      error: () => {
        this.updating = false;
        this.showToastMsg('Failed to update ticket.', 'error');
      }
    });
  }

  resolveTicket(): void {
    if (!this.ticket || !this.resolutionNotes.trim()) return;

    this.resolving = true;

    this.ticketService.resolveTicket(this.ticket.id, this.resolutionNotes).subscribe({
      next: () => {
        this.resolving = false;
        this.showToastMsg('Ticket resolved!', 'success');
        this.loadTicket(this.ticket!.id);
        this.resolutionNotes = '';
      },
      error: () => {
        this.resolving = false;
        this.showToastMsg('Failed to resolve ticket.', 'error');
      }
    });
  }

  private showToastMsg(message: string, type: 'success' | 'error'): void {
    this.toastMessage = message;
    this.toastType = type;
    this.showToast = true;
    setTimeout(() => this.showToast = false, 3000);
  }

  goBack(): void {
    this.router.navigate(['/tickets']);
  }
}
