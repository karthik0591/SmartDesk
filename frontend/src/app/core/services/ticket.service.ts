import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { Ticket, PaginatedResponse, TicketCreate, TicketUpdate, SimilarTicket } from '../models/ticket.model';

@Injectable({ providedIn: 'root' })
export class TicketService {
  private readonly API = `${environment.apiUrl}/tickets`;

  constructor(private http: HttpClient) {}

  getTickets(filters?: Record<string, string>): Observable<PaginatedResponse<Ticket>> {
    let params = new HttpParams();
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value) params = params.set(key, value);
      });
    }
    return this.http.get<PaginatedResponse<Ticket>>(`${this.API}/`, { params });
  }

  getTicket(id: string): Observable<Ticket> {
    return this.http.get<Ticket>(`${this.API}/${id}/`);
  }

  createTicket(ticket: TicketCreate): Observable<Ticket> {
    return this.http.post<Ticket>(`${this.API}/`, ticket);
  }

  updateTicket(id: string, update: TicketUpdate): Observable<Ticket> {
    return this.http.patch<Ticket>(`${this.API}/${id}/`, update);
  }

  resolveTicket(id: string, resolutionNotes: string): Observable<any> {
    return this.http.post(`${this.API}/${id}/resolve/`, { resolution_notes: resolutionNotes });
  }

  deleteTicket(id: string): Observable<void> {
    return this.http.delete<void>(`${this.API}/${id}/`);
  }

  getSimilarTickets(id: string): Observable<SimilarTicket[]> {
    return this.http.get<SimilarTicket[]>(`${this.API}/${id}/similar_tickets/`);
  }
}
