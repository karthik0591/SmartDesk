import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-status-badge',
  standalone: true,
  imports: [CommonModule],
  template: `
    <span class="badge" [ngClass]="badgeClass">{{ displayValue }}</span>
  `
})
export class StatusBadgeComponent {
  @Input() value: string = '';
  @Input() type: 'status' | 'priority' | 'role' = 'status';

  get badgeClass(): string {
    return `badge-${this.value?.replace(/ /g, '_')}`;
  }

  get displayValue(): string {
    if (!this.value) return '';
    return this.value.replace(/_/g, ' ');
  }
}
