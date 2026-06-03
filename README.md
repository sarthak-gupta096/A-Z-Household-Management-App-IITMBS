# A-Z Household Services Web Application

A full-stack, interactive web application developed using the Model-View-Controller (MVC) architecture. This platform serves as a dynamic bridge between customers requiring household tasks and professional service providers managing service requests.

## 🚀 Project Overview

**A-Z Household Services** streamlines the process of booking and managing domestic services. Customers can explore various service packages, hire verified service professionals, and track their service requests. Concurrently, service professionals can register, showcase their expertise, and accept or decline incoming service jobs based on availability. An administrative dashboard offers centralized management over services, professionals, and requests.

## 🛠️ Tech Stack & Dependencies

The application relies on a modern, robust selection of backend and frontend tools:

* **Backend Framework:** `Flask` (Python)
* **Database & ORM:** `SQLite` powered by `Flask-SQLAlchemy` (Object-Relational Mapping)
* **Templating Engine:** `Jinja2` for generating dynamic HTML content
* **Frontend UI & Layout:** `HTML5`, `CSS3`, and `Bootstrap` for responsive, mobile-friendly design
* **Security & Authentication:** `Werkzeug` utilities for password hashing and secure login sessions
* **Data Visualization:** `Chart.js` for rendering comprehensive metrics on the Admin Dashboard
* **HTTP Client:** `Requests` library for external API communication

---

## 📊 Database Schema Design

The application utilizes five core database entities structured to maintain integrity and scalable relationships:

### 1. Admin Table
Tracks administrative credentials for site moderation.
* `user_id` (Integer, Primary Key)
* `username` (String, Unique, Not Null)
* `password` (String, Not Null)

### 2. Customer Table
Stores user accounts requesting household services.
* `user_id` (Integer, Primary Key)
* `username` (String, Unique, Not Null)
* `password_hash` (String, Not Null)
* `fullname` (String, Not Null)
* `address` (String)
* `pincode` (Integer)
* `phone` (String)
* `flagged` (Boolean, Default: False)
* `is_admin` (Boolean, Default: False)
* `is_loggedin` (Boolean, Default: False)

### 3. Service Table
Defines the categories of services offered on the platform (e.g., Plumbing, Cleaning).
* `id` (Integer, Primary Key)
* `name` (String, Unique, Not Null)
* `price` (Integer) - Base package price
* `time_required` (Integer)
* `description` (String)

### 4. Professional Table
Profiles for service providers specializing in particular industries.
* `user_id` (Integer, Primary Key)
* `username` (String, Unique, Not Null)
* `password_hash` (String, Not Null)
* `fullname` (String, Not Null)
* `service_name` (String)
* `description` (String, Not Null)
* `price` (Integer) - Individual customized pricing
* `exp` (Integer) - Years of experience
* `address` (String)
* `pincode` (Integer)
* `phone` (String)
* `flagged` (Boolean, Default: False)
* `sect` (Integer, Foreign Key pointing to `Service.id`)
* `is_admin` (Boolean, Default: False)
* `is_available` (Boolean, Default: True)
* `is_blocked` (Boolean, Default: False)

### 5. ServiceRequest Table
The transactional bridge connecting a customer order to a specific professional and service type.
* `id` (Integer, Primary Key)
* `service_id` (Integer, Foreign Key pointing to `Service.id`, Not Null)
* `customer_id` (Integer, Foreign Key pointing to `Customer.user_id`, Not Null)
* `professional_id` (Integer, Foreign Key pointing to `Professional.user_id`, Not Null)
* `date_of_rqst` (Date)
* `date_of_comp` (Date)
* `status` (String, Not Null) - e.g., Requested, Accepted, Rejected, Closed
* `rating` (Integer) - User feedback score

### Entity Relationships
* **Customer ↔ ServiceRequest:** One-to-Many (A customer can initiate multiple service requests)
* **Professional ↔ ServiceRequest:** One-to-Many (A service provider can accept multiple service orders)
* **Service ↔ Professional:** One-to-Many (A general service category can be serviced by multiple registered professionals)
* **Service ↔ ServiceRequest:** One-to-Many (A service category can map to multiple transactional requests)

---

## ⚡ Key Features

### 🔐 Authentication & Multi-Role Support
* Separate registration and login dashboards tailored for **Customers** and **Professionals**.
* Secure authentication powered by `Werkzeug` password hashing to safeguard account credentials.

### Admin Powers
* **Service Management:** Complete CRUD operations (Create, Read, Update, Delete) on global services and base prices.
* **Ecosystem Monitoring:** Complete visibility over all registered professionals, clients, and active/historical requests.
* **Moderation Controls:** Ability to block/unblock problematic service professionals or flag users.
* **Visual Analytics:** Interactive database metrics charts generated directly on the admin dashboard via `Chart.js`.

### Customer Experience
* Browse through available service categories and pick packages best suited for household tasks.
* Instantly book service professionals matching specific localized criteria.
* Review system to close out completed requests and leave star ratings for transparency.

### 🛠️ Professional Workspace
* Create a customizable profile highlighting experience, descriptions, and personalized pricing models.
* Interactive dashboard to view, accept, or reject pending service requests based on schedule and real-time availability.

---

## 📂 Architecture Overview
This project strictly implements a clean **Model-View-Controller (MVC)** software architecture:
* **Models:** Python classes mapping to SQLAlchemy schemas handling core database interactions.
* **Views:** Interactive frontend layouts written using HTML, CSS, Bootstrap components, and dynamic Jinja2 syntax blocks.
* **Controllers:** Flask routes and backend functions managing business application logic, authentication, and routing requests.

---

## 👤 Author
* **Name:** Sarthak Gupta
* **Institution:** IIT Madras (BS Degree in Data Science and Programming)
* **Contact:** 22f1000376@ds.study.iitm.ac.in
