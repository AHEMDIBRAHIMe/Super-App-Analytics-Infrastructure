import json
import uuid
import random
from datetime import datetime, timedelta

try:
    from faker import Faker
except ImportError:
    print("Please run: pip install faker")
    exit(1)

fake = Faker('ar_SA')

SERVICES = [1, 2, 3, 4] # Corresponds to dim_services
EVENT_TYPES = ['app_open', 'click', 'search', 'add_to_cart', 'order_placed', 'payment_success', 'review_submitted']

def generate_events(num_users=100, num_events=1000, output_file='events.json'):
    # Generate mock users
    users = []
    for _ in range(num_users):
        users.append({
            'user_id': str(uuid.uuid4()),
            'name': fake.name(),
            'registration_date': fake.date_time_between(start_date='-1y', end_date='now').isoformat(),
            'country': random.choice(['Saudi Arabia', 'UAE', 'Egypt', 'Kuwait']),
            'device_type': random.choice(['iOS', 'Android', 'Web'])
        })
    
    # Generate mock events
    events = []
    for _ in range(num_events):
        user = random.choice(users)
        event_type = random.choice(EVENT_TYPES)
        
        # Only assign revenue to specific events
        revenue = 0.0
        if event_type in ['order_placed', 'payment_success']:
            revenue = round(random.uniform(10.0, 500.0), 2)
            
        session_duration = random.randint(10, 1800) # seconds
        
        events.append({
            'event_id': str(uuid.uuid4()),
            'user': user,
            'service_id': random.choice(SERVICES),
            'event_type': event_type,
            'timestamp': fake.date_time_between(start_date='-30d', end_date='now').isoformat(),
            'revenue': revenue,
            'session_duration_seconds': session_duration
        })
    
    # Save to JSON
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(events, f, ensure_ascii=False, indent=4)
        
    print(f"Generated {num_events} events for {num_users} users in {output_file}")

if __name__ == "__main__":
    generate_events(num_users=50, num_events=2000, output_file='data/raw_events.json')
