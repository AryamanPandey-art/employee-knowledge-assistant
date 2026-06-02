from sqlalchemy import Column, Integer, String, Date, Index
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Employee(Base):
    """ORM model for the employees table."""
    
    __tablename__ = "employees"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    department = Column(String(50), nullable=False)
    designation = Column(String(50), nullable=False)
    hobby = Column(String(50), nullable=True)
    experience_years = Column(Integer, nullable=False)
    joining_date = Column(Date, nullable=False)
    
    # Indexes for frequently queried columns
    __table_args__ = (
        Index('ix_employee_name', 'name'),
        Index('ix_employee_department', 'department'),
        Index('ix_employee_designation', 'designation'),
    )
    
    def __repr__(self):
        return f"<Employee(id={self.id}, name='{self.name}', department='{self.department}')>"


class Customer(Base):
    """ORM model for the customers table."""
    
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    city = Column(String(50), nullable=False)
    email = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=False)
    customer_since = Column(Date, nullable=False)
    
    # Indexes for frequently queried columns
    __table_args__ = (
        Index('ix_customer_name', 'name'),
        Index('ix_customer_city', 'city'),
    )
    
    def __repr__(self):
        return f"<Customer(id={self.id}, name='{self.name}', city='{self.city}')>"
