import os
import joblib
from django.core.management.base import BaseCommand
from django.conf import settings
from core.models import Ticket, Category
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
import random

class Command(BaseCommand):
    help = 'Generate synthetic IT tickets and train ML models for auto-triage'

    def handle(self, *args, **options):
        # We need categories to exist. Let's check them.
        categories = list(Category.objects.all())
        if not categories:
            self.stdout.write(self.style.ERROR('No categories found. Run seed_admin first.'))
            return

        cat_names = [c.name for c in categories]

        # Synthetic data generation logic
        self.stdout.write('Generating synthetic data...')
        
        # Sample phrases
        samples = {
            'network': [
                "VPN keeps dropping connection.",
                "Cannot access internal websites from home.",
                "Wi-Fi is extremely slow in conference room A.",
                "Getting DNS resolution errors when trying to connect to github.",
                "Lost connection to the corporate network.",
            ],
            'hardware': [
                "My mouse is double clicking on its own.",
                "Monitor is flickering.",
                "Need a replacement laptop charger.",
                "Keyboard keys are sticking.",
                "The printer on the 3rd floor is out of toner and paper jammed.",
            ],
            'software': [
                "Adobe Acrobat keeps crashing when I open a PDF.",
                "Microsoft Word is stuck on loading screen.",
                "Need a license for IntelliJ IDEA.",
                "Zoom audio is not working.",
                "Slack won't open after the latest update.",
            ],
            'access-request': [
                "Please grant me access to the AWS production account.",
                "I need permissions for the marketing shared drive.",
                "New employee needs Jira access.",
                "My password expired and I am locked out.",
                "Requesting admin rights for my local machine.",
            ]
        }

        priorities = ['low', 'medium', 'high', 'critical']
        
        X_texts = []
        y_categories = []
        y_priorities = []

        # Generate ~500 tickets
        for _ in range(500):
            # Pick a category
            cat_name = random.choice(list(samples.keys()))
            base_text = random.choice(samples[cat_name])
            
            # Add some noise to make them unique
            noise = random.choice([" Since yesterday.", " Urgent help needed.", " It's been happening a lot.", " Anyone else seeing this?", ""])
            title = base_text + noise
            description = "Detailed issue: " + base_text + " I've already tried restarting." + noise
            
            X_texts.append(title + " " + description)
            y_categories.append(cat_name)
            
            # Simple heuristic for priority for training
            if "urgent" in title.lower() or "crashing" in title.lower():
                priority = random.choice(['high', 'critical'])
            elif "need a license" in title.lower() or "replacement" in title.lower():
                priority = random.choice(['low', 'medium'])
            else:
                priority = random.choice(['medium', 'high'])
                
            y_priorities.append(priority)

        self.stdout.write('Training Category Model...')
        cat_pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(stop_words='english')),
            ('clf', LogisticRegression(max_iter=1000))
        ])
        cat_pipeline.fit(X_texts, y_categories)
        cat_accuracy = cat_pipeline.score(X_texts, y_categories)
        self.stdout.write(self.style.SUCCESS(f'Category Model trained. Accuracy: {cat_accuracy:.2f}'))

        self.stdout.write('Training Priority Model...')
        pri_pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(stop_words='english')),
            ('clf', LogisticRegression(max_iter=1000))
        ])
        pri_pipeline.fit(X_texts, y_priorities)
        pri_accuracy = pri_pipeline.score(X_texts, y_priorities)
        self.stdout.write(self.style.SUCCESS(f'Priority Model trained. Accuracy: {pri_accuracy:.2f}'))

        # Save models
        ml_dir = os.path.join(settings.BASE_DIR, 'ml_models')
        os.makedirs(ml_dir, exist_ok=True)
        
        cat_model_path = os.path.join(ml_dir, 'category_model.joblib')
        pri_model_path = os.path.join(ml_dir, 'priority_model.joblib')
        
        joblib.dump(cat_pipeline, cat_model_path)
        joblib.dump(pri_pipeline, pri_model_path)
        
        self.stdout.write(self.style.SUCCESS(f'Models saved to {ml_dir}'))
