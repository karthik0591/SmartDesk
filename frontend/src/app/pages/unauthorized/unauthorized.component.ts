import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';

@Component({
  selector: 'app-unauthorized',
  standalone: true,
  imports: [CommonModule, RouterModule],
  template: `
    <div class="unauthorized-page">
      <div class="unauthorized-card glass-card animate-fade-in-up">
        <div class="unauthorized-icon">🔒</div>
        <h1 class="unauthorized-title">Access Denied</h1>
        <p class="unauthorized-message">
          You don't have permission to access this page.
          Please contact your administrator if you believe this is an error.
        </p>
        <a routerLink="/dashboard" class="btn btn-primary" id="go-dashboard-btn">
          ← Back to Dashboard
        </a>
      </div>
    </div>
  `,
  styles: [`
    .unauthorized-page {
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }

    .unauthorized-card {
      text-align: center;
      padding: 48px 40px;
      max-width: 440px;
    }

    .unauthorized-icon {
      font-size: 3.5rem;
      margin-bottom: 20px;
    }

    .unauthorized-title {
      font-size: 1.5rem;
      font-weight: 700;
      color: var(--text-primary);
      margin-bottom: 12px;
    }

    .unauthorized-message {
      font-size: 0.9375rem;
      color: var(--text-secondary);
      line-height: 1.6;
      margin-bottom: 28px;
    }
  `]
})
export class UnauthorizedComponent {}
