import { User } from './user.model';

export interface Category {
  id: string;
  name: string;
  description: string | null;
}

export interface Asset {
  id: string;
  name: string;
  asset_type: 'hardware' | 'software';
  serial_number: string | null;
  status: 'available' | 'assigned' | 'retired';
}

export interface TicketResolution {
  id: string;
  resolved_by: User;
  resolution_notes: string;
  resolved_at: string;
}

export interface Ticket {
  id: string;
  title: string;
  description?: string;
  status: 'open' | 'in_progress' | 'resolved' | 'closed';
  priority: 'low' | 'medium' | 'high' | 'critical';
  category: Category | null;
  created_by: User;
  assigned_to: User | null;
  asset: string | null;
  predicted_category: string | null;
  predicted_priority: string | null;
  prediction_confidence: number | null;
  resolution?: TicketResolution;
  created_at: string;
  updated_at: string;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface TicketCreate {
  title: string;
  description: string;
  priority?: string;
  category?: string;
}

export interface TicketUpdate {
  status?: string;
  priority?: string;
  category?: string;
  assigned_to?: string;
}

export interface SimilarTicket {
  id: string;
  title: string;
  similarity_score: number;
  resolution_notes: string;
}

