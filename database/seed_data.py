from datetime import datetime, timedelta
from random import choice, randint
from typing import List

from database.models import Employee, Customer
from database.connection import get_session_factory


# Predefined data pools
DEPARTMENTS = ["HR", "IT", "Finance", "Marketing", "Operations"]
HOBBIES = ["Cricket", "Football", "Reading", "Gaming", "Photography", "Traveling"]
CITIES = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Pune", "Hyderabad", "Ahmedabad"]
FIRST_NAMES = [
    "Rahul", "Priya", "Amit", "Sneha", "Vikram", "Anita", "Rajesh", "Kavita",
    "Suresh", "Meena", "Deepak", "Pooja", "Arun", "Neha", "Sanjay", "Rekha",
    "Manish", "Sunita", "Vijay", "Lakshmi", "Ravi", "Savita", "Dinesh", "Geeta"
]
LAST_NAMES = [
    "Sharma", "Patel", "Singh", "Kumar", "Verma", "Reddy", "Gupta", "Sharma",
    "Mehta", "Jain", "Agarwal", "Nair", "Iyer", "Pillai", "Chopra", "Kapoor"
]


def seed_employees(db_session) -> int:
    """
    Generate and insert 20 realistic employee records.
    
    Args:
        db_session: SQLAlchemy database session
        
    Returns:
        int: Number of employees created
    """
    employees = []
    
    for _ in range(20):
        name = f"{choice(FIRST_NAMES)} {choice(LAST_NAMES)}"
        age = randint(22, 55)
        department = choice(DEPARTMENTS)
        designation = get_designation_for_department(department)
        hobby = choice(HOBBIES)
        experience_years = randint(1, 30)
        
        # Calculate joining date based on experience
        joining_date = datetime.now() - timedelta(days=experience_years * 365)
        
        employee = Employee(
            name=name,
            age=age,
            department=department,
            designation=designation,
            hobby=hobby,
            experience_years=experience_years,
            joining_date=joining_date.date()
        )
        employees.append(employee)
    
    db_session.add_all(employees)
    db_session.commit()
    
    return len(employees)


def get_designation_for_department(department: str) -> str:
    """Get a realistic designation based on department."""
    designations = {
        "HR": ["HR Manager", "HR Executive", "Recruiter", "HR Analyst"],
        "IT": ["Software Engineer", "Senior Developer", "Tech Lead", "System Administrator"],
        "Finance": ["Financial Analyst", "Accountant", "Finance Manager", "Auditor"],
        "Marketing": ["Marketing Manager", "Content Writer", "SEO Specialist", "Brand Manager"],
        "Operations": ["Operations Manager", "Logistics Coordinator", "Supply Chain Analyst"]
    }
    return choice(designations.get(department, ["Associate"]))


def seed_customers(db_session) -> int:
    """
    Generate and insert 20 realistic customer records.
    
    Args:
        db_session: SQLAlchemy database session
        
    Returns:
        int: Number of customers created
    """
    customers = []
    
    for i in range(20):
        name = f"{choice(FIRST_NAMES)} {choice(LAST_NAMES)}"
        city = choice(CITIES)
        email = f"{name.lower().replace(' ', '.')}@example.com"
        phone = f"+91-{randint(7000000000, 9999999999)}"
        
        # Customer since date between 2018-2024
        customer_since = datetime(2018, 1, 1) + timedelta(
            days=randint(0, 365 * 6)
        )
        
        customer = Customer(
            name=name,
            city=city,
            email=email,
            phone=phone,
            customer_since=customer_since.date()
        )
        customers.append(customer)
    
    db_session.add_all(customers)
    db_session.commit()
    
    return len(customers)


def seed_all_data() -> None:
    """
    Seed the database with sample employee and customer data.
    
    This function creates a database session, seeds both tables,
    and prints a summary of the operation.
    """
    SessionLocal = get_session_factory()
    db = SessionLocal()
    try:
        # Clear existing data
        db.query(Employee).delete()
        db.query(Customer).delete()
        db.commit()
        
        # Seed new data
        employee_count = seed_employees(db)
        customer_count = seed_customers(db)
        
        print(f"✓ Seeded {employee_count} employees")
        print(f"✓ Seeded {customer_count} customers")
        print(f"✓ Database seeding complete")
        
    except Exception as e:
        db.rollback()
        print(f"✗ Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    from database.schema import init_database
    init_database()
    seed_all_data()
