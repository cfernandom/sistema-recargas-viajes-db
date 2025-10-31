from abc import ABC, abstractmethod
from datetime import datetime, timedelta
import random
from faker import Faker
from config.settings import GENERATION_CONFIG


class BaseGenerator(ABC):
    """Base class for all data generators"""

    def __init__(self, locale='es_CO'):
        """Initialize with Colombian locale for realistic data"""
        self.fake = Faker(locale)
        self.config = GENERATION_CONFIG

    @abstractmethod
    def generate_record(self, **kwargs):
        """Generate a single record for the table"""
        pass

    @abstractmethod
    def generate_batch(self, count, **kwargs):
        """Generate multiple records"""
        pass

    def random_date_between(self, start_date, end_date):
        """Generate random date between two dates"""
        time_between = end_date - start_date
        days_between = time_between.days
        random_days = random.randrange(days_between)
        return start_date + timedelta(days=random_days)

    def random_date_past_years(self, years):
        """Generate random date in the past N years"""
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=years * 365)
        return self.random_date_between(start_date, end_date)

    def random_phone_number(self):
        """Generate Colombian phone number"""
        # Mobile numbers: 3XX XXXXXXX
        area_codes = ['01', '02', '05', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19']
        area = random.choice(area_codes)
        number = ''.join([str(random.randint(0, 9)) for _ in range(7)])
        return f"3{area}{number}"

    def random_cedula(self):
        """Generate Colombian ID number (cédula)"""
        from config.settings import CEDULA_MIN, CEDULA_MAX
        return str(random.randint(CEDULA_MIN, CEDULA_MAX))

    def random_email(self, first_name, last_name):
        """Generate realistic email based on names"""
        domains = ['gmail.com', 'hotmail.com', 'yahoo.com', 'outlook.com', 'yahoo.es']
        patterns = [
            f"{first_name.lower()}.{last_name.lower()}",
            f"{first_name.lower()}{last_name.lower()}",
            f"{first_name.lower()}{random.randint(1, 999)}",
            f"{first_name.lower()}.{last_name.lower()}{random.randint(1, 99)}"
        ]
        username = random.choice(patterns)
        domain = random.choice(domains)
        return f"{username}@{domain}"

    def random_address(self):
        """Generate Colombian address"""
        from config.settings import ADDRESS_PATTERNS
        pattern = random.choice(ADDRESS_PATTERNS)
        return pattern.format(
            street=random.randint(1, 200),
            number1=random.randint(1, 99),
            number2=random.randint(1, 99)
        )