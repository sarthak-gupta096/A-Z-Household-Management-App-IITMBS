import os
from datetime import datetime
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class Admin(db.Model):
    user_id=db.Column(db.Integer,primary_key=True)
    username=db.Column(db.String(100),unique=True,nullable=False)
    password=db.Column(db.String(64),nullable=False)
    
class Customer(db.Model):
    user_id=db.Column(db.Integer,primary_key=True)
    username=db.Column(db.String(100),unique=True,nullable=False)
    password_hash=db.Column(db.String(64),nullable=False)
    fullname=db.Column(db.String,nullable=False)
    address=db.Column(db.String(100))
    pincode=db.Column(db.Integer)
    service_request=db.relationship('ServiceRequest',backref='customer',cascade='all,delete')                   # customer -> service request ( one to many rel)
    phone=db.Column(db.String(10))
    is_admin = db.Column(db.Boolean, nullable=False, default=False)
    is_loggedIn=db.Column(db.Boolean,nullable=False,default=False)





class Service(db.Model):                                             
    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(32),unique=True,nullable=False)
    price=db.Column(db.Integer)
    time_required=db.Column(db.Integer)
    description=db.Column(db.String)
    professionals=db.relationship('Professional',backref='service',cascade='all,delete')                        # service -> professional ( one to many rel )
    


class Professional(db.Model):
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(64), nullable=False)
    fullname = db.Column(db.String, nullable=False)
    service_name = db.Column(db.String, nullable=True)  
    description=db.Column(db.String,nullable=False)
    price=db.Column(db.Integer)
    exp = db.Column(db.Integer)
    address = db.Column(db.String)
    pincode = db.Column(db.Integer)
    approved = db.Column(db.Boolean, nullable=False, default=False)
    sect = db.Column(db.Integer, db.ForeignKey('service.id'))                                                   # foreign key to Service
    phone=db.Column(db.String(10))
    is_admin = db.Column(db.Boolean, nullable=False, default=False)
    servicerequests=db.relationship('ServiceRequest',backref='professional',cascade='all,delete')               # One to many rel Professional -> ServiceRequest
    is_available=db.Column(db.Boolean,nullable=False,default=True)
    is_blocked = db.Column(db.Boolean, nullable=False, default=False) 



class ServiceRequest(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    service_id=db.Column(db.Integer,db.ForeignKey('service.id'),nullable=False)                                 # foreign key to Service
    customer_id=db.Column(db.Integer,db.ForeignKey('customer.user_id'),nullable=False)                          # foreign key to Customer
    professional_id=db.Column(db.Integer,db.ForeignKey('professional.user_id'),nullable=False)                  # foreign key to Professional
    date_of_rqst=db.Column(db.Date)
    date_of_comp=db.Column(db.Date)
    status=db.Column(db.String,nullable=False)
    rating=db.Column(db.Integer)
    

customer = db.relationship(
        "Customer",
        foreign_keys=['customer.user_id']
)
professional = db.relationship(
        "Professional",
        foreign_keys=['professional.user_id']
    )



