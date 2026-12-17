from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from marketplace.models import MemberProfile, ServiceCategory, WorkerProfile


class Command(BaseCommand):
    help = 'Add service categories and clearly labeled sample worker profiles.'

    def handle(self, *args, **options):
        category_data = {
            'Plumbing': 'Repairs, installations and water systems.',
            'Electrical': 'Safe electrical repairs and installations.',
            'Carpentry': 'Furniture, fittings and woodwork.',
            'Cleaning': 'Home and office cleaning services.',
            'Mechanics': 'Vehicle inspection, repair and maintenance.',
            'Painting': 'Interior, exterior and finishing work.',
        }
        categories = {name: ServiceCategory.objects.get_or_create(name=name, defaults={'description': description})[0] for name, description in category_data.items()}
        samples = [
            ('jean-bosco-demo', 'Jean Bosco (Demo)', 'Nyamirambo', 7, 6000, 'Plumbing', 'Seven years helping households with taps, pipes and bathroom fittings.'),
            ('aline-uwase-demo', 'Aline Uwase (Demo)', 'Kimironko', 5, 7500, 'Electrical', 'Careful electrical installations and troubleshooting for homes and small businesses.'),
            ('eric-ndayisenga-demo', 'Eric Ndayisenga (Demo)', 'Kacyiru', 4, 5000, 'Cleaning', 'Reliable home and office cleaning with attention to the details.'),
            ('claudine-mukamana-demo', 'Claudine Mukamana (Demo)', 'Gatsata', 8, 9000, 'Mechanics', 'Vehicle servicing, inspections and practical repair advice.'),
            ('samuel-habimana-demo', 'Samuel Habimana (Demo)', 'Remera', 6, 8000, 'Carpentry', 'Custom shelves, doors and furniture repairs made to fit.'),
        ]
        User = get_user_model()
        for username, name, location, years, rate, category_name, bio in samples:
            user, created = User.objects.get_or_create(username=username, defaults={'first_name': name, 'email': ''})
            if created:
                user.set_unusable_password()
                user.save(update_fields=['password'])
            member, _ = MemberProfile.objects.get_or_create(user=user, defaults={'role': MemberProfile.WORKER, 'location': location})
            worker, _ = WorkerProfile.objects.get_or_create(member=member, defaults={'years_experience': years, 'hourly_rate': rate, 'bio': bio})
            worker.categories.add(categories[category_name])
        self.stdout.write(self.style.SUCCESS('UMURANGA categories and sample worker profiles are ready.'))
