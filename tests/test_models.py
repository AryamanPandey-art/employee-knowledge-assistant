import pytest
from datetime import date

from database.models import Employee, Customer, Base


class TestEmployeeModel:
    """Tests for Employee model."""
    
    def test_employee_model_creation(self):
        """Test creating an Employee instance with all fields."""
        employee = Employee(
            name="Rahul Sharma",
            age=28,
            department="IT",
            designation="Software Engineer",
            hobby="Cricket",
            experience_years=5,
            joining_date=date(2020, 1, 15)
        )
        
        assert employee.name == "Rahul Sharma"
        assert employee.age == 28
        assert employee.department == "IT"
        assert employee.designation == "Software Engineer"
        assert employee.hobby == "Cricket"
        assert employee.experience_years == 5
        assert employee.joining_date == date(2020, 1, 15)
    
    def test_employee_repr(self):
        """Test the __repr__ method of Employee."""
        employee = Employee(
            id=1,
            name="Rahul Sharma",
            age=28,
            department="IT",
            designation="Software Engineer",
            hobby="Cricket",
            experience_years=5,
            joining_date=date(2020, 1, 15)
        )
        
        repr_str = repr(employee)
        assert "Employee" in repr_str
        assert "1" in repr_str
        assert "Rahul Sharma" in repr_str
        assert "IT" in repr_str
    
    def test_employee_indexes(self):
        """Test that Employee model has indexes defined."""
        # Check that __table_args__ contains indexes
        assert hasattr(Employee, '__table_args__')
        table_args = Employee.__table_args__
        
        # Should be a tuple containing Index objects
        assert isinstance(table_args, tuple)
        assert len(table_args) == 3  # Three indexes: name, department, designation


class TestCustomerModel:
    """Tests for Customer model."""
    
    def test_customer_model_creation(self):
        """Test creating a Customer instance with all fields."""
        customer = Customer(
            name="Priya Patel",
            city="Mumbai",
            email="priya.patel@example.com",
            phone="+91-9876543210",
            customer_since=date(2021, 5, 20)
        )
        
        assert customer.name == "Priya Patel"
        assert customer.city == "Mumbai"
        assert customer.email == "priya.patel@example.com"
        assert customer.phone == "+91-9876543210"
        assert customer.customer_since == date(2021, 5, 20)
    
    def test_customer_repr(self):
        """Test the __repr__ method of Customer."""
        customer = Customer(
            id=1,
            name="Priya Patel",
            city="Mumbai",
            email="priya.patel@example.com",
            phone="+91-9876543210",
            customer_since=date(2021, 5, 20)
        )
        
        repr_str = repr(customer)
        assert "Customer" in repr_str
        assert "1" in repr_str
        assert "Priya Patel" in repr_str
        assert "Mumbai" in repr_str
    
    def test_customer_indexes(self):
        """Test that Customer model has indexes defined."""
        # Check that __table_args__ contains indexes
        assert hasattr(Customer, '__table_args__')
        table_args = Customer.__table_args__
        
        # Should be a tuple containing Index objects
        assert isinstance(table_args, tuple)
        assert len(table_args) == 2  # Two indexes: name, city


class TestBase:
    """Tests for Base declarative class."""
    
    def test_base_is_defined(self):
        """Test that Base is defined and can be used."""
        assert Base is not None
        assert hasattr(Base, 'metadata')
