import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { SidebarComponent } from '../../shared/components/sidebar/sidebar.component';
import { HeaderComponent } from '../../shared/components/header/header.component';
import { TicketService } from '../../core/services/ticket.service';
import { CategoryService } from '../../core/services/category.service';
import { AssetService } from '../../core/services/asset.service';
import { Category, Asset } from '../../core/models/ticket.model';

@Component({
  selector: 'app-ticket-create',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterModule, SidebarComponent, HeaderComponent],
  templateUrl: './ticket-create.component.html',
  styleUrls: ['./ticket-create.component.css']
})
export class TicketCreateComponent implements OnInit {
  ticketForm: FormGroup;
  categories: Category[] = [];
  assets: Asset[] = [];
  loading = false;
  error = '';
  showToast = false;
  toastMessage = '';

  constructor(
    private fb: FormBuilder,
    private ticketService: TicketService,
    private categoryService: CategoryService,
    private assetService: AssetService,
    private router: Router
  ) {
    this.ticketForm = this.fb.group({
      title: ['', [Validators.required, Validators.minLength(5)]],
      description: ['', [Validators.required, Validators.minLength(20)]],
      priority: ['medium'],
      category: [''],
      asset: ['']
    });
  }

  ngOnInit(): void {
    this.categoryService.getCategories().subscribe({
      next: (cats) => this.categories = cats,
      error: () => {} // Categories are optional
    });
    this.assetService.getAssets().subscribe({
      next: (assets) => this.assets = assets,
      error: () => {} 
    });
  }

  onSubmit(): void {
    if (this.ticketForm.invalid) {
      this.ticketForm.markAllAsTouched();
      return;
    }

    this.loading = true;
    this.error = '';

    const formValue = this.ticketForm.value;
    const payload: any = {
      title: formValue.title,
      description: formValue.description,
    };
    if (formValue.priority) payload.priority = formValue.priority;
    if (formValue.category) payload.category = formValue.category;
    if (formValue.asset) payload.asset = formValue.asset;

    this.ticketService.createTicket(payload).subscribe({
      next: () => {
        this.loading = false;
        this.showToastMessage('Ticket created successfully!');
        setTimeout(() => this.router.navigate(['/tickets']), 1500);
      },
      error: (err) => {
        this.loading = false;
        this.error = err.error?.detail || 'Failed to create ticket. Please try again.';
      }
    });
  }

  private showToastMessage(message: string): void {
    this.toastMessage = message;
    this.showToast = true;
    setTimeout(() => this.showToast = false, 3000);
  }
  get isHardwareCategory(): boolean {
    const catId = this.ticketForm.get('category')?.value;
    const cat = this.categories.find(c => c.id === catId);
    return cat?.name.toLowerCase() === 'hardware';
  }
}
