from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import Category, SLA, Asset

User = get_user_model()


class Command(BaseCommand):
    help = 'Create initial admin user and seed categories'

    def add_arguments(self, parser):
        parser.add_argument('--username', type=str, default='admin')
        parser.add_argument('--email', type=str, default='admin@smartdesk.local')
        parser.add_argument('--password', type=str, default='admin123!@#')

    def handle(self, *args, **options):
        username = options['username']
        email = options['email']
        password = options['password']

        # Create admin user
        if not User.objects.filter(username=username).exists():
            User.objects.create_superuser(
                username=username,
                email=email,
                password=password,
                first_name='System',
                last_name='Admin',
                department='IT'
            )
            self.stdout.write(self.style.SUCCESS(f'Admin user "{username}" created successfully.'))
        else:
            self.stdout.write(self.style.WARNING(f'Admin user "{username}" already exists.'))

        # Create sample agent and employee
        if not User.objects.filter(username='agent1').exists():
            User.objects.create_user(
                username='agent1',
                email='agent1@smartdesk.local',
                password='agent123!@#',
                first_name='Sarah',
                last_name='Chen',
                role='agent',
                department='IT Support'
            )
            self.stdout.write(self.style.SUCCESS('Agent user "agent1" created.'))

        if not User.objects.filter(username='employee1').exists():
            User.objects.create_user(
                username='employee1',
                email='employee1@smartdesk.local',
                password='employee123!@#',
                first_name='John',
                last_name='Doe',
                role='employee',
                department='Marketing'
            )
            self.stdout.write(self.style.SUCCESS('Employee user "employee1" created.'))

        # Seed categories
        categories = [
            ('network', 'Network connectivity, VPN, Wi-Fi, and DNS issues'),
            ('hardware', 'Physical equipment, peripherals, and device issues'),
            ('software', 'Application installations, crashes, licenses, and updates'),
            ('access-request', 'Account creation, permission changes, and access provisioning'),
        ]
        for name, description in categories:
            cat, created = Category.objects.get_or_create(
                name=name,
                defaults={'description': description}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Category "{name}" created.'))

        # Seed SLAs
        slas = [
            ('critical', 1, 4),
            ('high', 4, 12),
            ('medium', 12, 48),
            ('low', 24, 72),
        ]
        for priority, resp, res in slas:
            sla, created = SLA.objects.get_or_create(
                priority=priority,
                defaults={'response_time_hours': resp, 'resolution_time_hours': res}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'SLA for "{priority}" created.'))

        # Seed Assets
        assets = [
            ('LPT-MAC-01', 'hardware', 'MacBook Pro M3 Max'),
            ('LPT-WIN-01', 'hardware', 'ThinkPad T14'),
            ('MON-4K-01', 'hardware', 'Dell Ultrasharp 27'),
            ('SW-ADOBE-01', 'software', 'Adobe Creative Cloud License'),
        ]
        for serial, atype, name in assets:
            asset, created = Asset.objects.get_or_create(
                serial_number=serial,
                defaults={'name': name, 'asset_type': atype, 'status': 'available'}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Asset "{name}" created.'))

        self.stdout.write(self.style.SUCCESS('\nSeed complete! Login credentials:'))
        self.stdout.write(f'  Admin:    admin / admin123!@#')
        self.stdout.write(f'  Agent:    agent1 / agent123!@#')
        self.stdout.write(f'  Employee: employee1 / employee123!@#')
