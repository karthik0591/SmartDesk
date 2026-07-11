import { Component, Input, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { AuthService } from '../../../core/services/auth.service';
import { User } from '../../../core/models/user.model';

@Component({
  selector: 'app-sidebar',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './sidebar.component.html',
  styleUrls: ['./sidebar.component.css']
})
export class SidebarComponent implements OnInit {
  collapsed = false;
  currentUser: User | null = null;

  constructor(private authService: AuthService) {}

  ngOnInit(): void {
    this.authService.currentUser$.subscribe(user => {
      this.currentUser = user;
    });
  }

  toggleCollapse(): void {
    this.collapsed = !this.collapsed;
  }

  logout(): void {
    this.authService.logout();
  }

  get userInitials(): string {
    if (!this.currentUser) return '?';
    const first = this.currentUser.first_name?.charAt(0) || '';
    const last = this.currentUser.last_name?.charAt(0) || '';
    return (first + last).toUpperCase() || this.currentUser.username.charAt(0).toUpperCase();
  }

  get userDisplayName(): string {
    if (!this.currentUser) return '';
    if (this.currentUser.first_name) {
      return `${this.currentUser.first_name} ${this.currentUser.last_name || ''}`.trim();
    }
    return this.currentUser.username;
  }

  get canCreateTicket(): boolean {
    return this.currentUser?.role === 'employee' || this.currentUser?.role === 'admin';
  }
}
