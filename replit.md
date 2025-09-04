# CSV Matrix Analyzer

## Overview

The CSV Matrix Analyzer is a Flask-based web application designed to upload, validate, store, and analyze CSV files containing 10x30 matrices with integer values between 0-9. The application provides a complete matrix management system with features like soft deletion (trash system), matrix visualization, frequency analysis, and a clean web interface for matrix operations.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Template Engine**: Jinja2 templates with Flask's built-in rendering system
- **UI Framework**: Bootstrap 5 for responsive design and components
- **Icon System**: Feather Icons for consistent iconography
- **Typography**: Inter font family from Google Fonts for modern appearance
- **Styling**: Custom CSS with Google Material Design-inspired color scheme and variables
- **JavaScript**: Vanilla JavaScript for basic interactions, form validation, and UI enhancements

### Backend Architecture
- **Web Framework**: Flask with Blueprint-style route organization
- **Database ORM**: SQLAlchemy with Flask-SQLAlchemy extension using DeclarativeBase
- **Data Processing**: Pandas for CSV parsing and NumPy for matrix operations
- **File Handling**: Werkzeug's secure_filename for safe file uploads with 16MB size limit
- **Session Management**: Flask's built-in session handling with configurable secret key
- **Middleware**: ProxyFix for proper HTTPS URL generation behind proxies

### Data Storage Solutions
- **Primary Database**: SQLite for development with PostgreSQL support via DATABASE_URL environment variable
- **Connection Pooling**: SQLAlchemy engine with 300-second pool recycle and pre-ping health checks
- **Data Model**: Single Matrix model with soft deletion capabilities
- **Matrix Storage**: JSON serialization of matrix data as TEXT field
- **Audit Trail**: Upload and update timestamps for all matrices

### Authentication and Authorization
- **Current State**: No authentication system implemented
- **Session Security**: Configurable session secret key via environment variables
- **File Security**: Secure filename handling and file type validation

### Core Features
- **Matrix Validation**: Strict validation for 10x30 dimensions and 0-9 integer values
- **Soft Deletion**: Trash system with 30-day auto-cleanup for deleted matrices
- **Matrix Analysis**: Frequency analysis and statistical calculations
- **CRUD Operations**: Complete matrix lifecycle management (Create, Read, Update, Delete)
- **Dashboard**: Statistics overview and recent matrix display

## External Dependencies

### Python Packages
- **Flask**: Core web framework for routing and request handling
- **Flask-SQLAlchemy**: Database ORM integration with Flask
- **Pandas**: CSV file processing and data manipulation
- **NumPy**: Mathematical operations on matrix data
- **Werkzeug**: WSGI utilities and security helpers

### Frontend Libraries
- **Bootstrap 5**: CSS framework from CDN for responsive UI components
- **Feather Icons**: Icon library from CDN for consistent iconography
- **Google Fonts**: Inter font family for typography

### Infrastructure
- **Database**: SQLite (default) with PostgreSQL compatibility
- **File Storage**: Local filesystem for CSV uploads
- **Logging**: Python's built-in logging module with DEBUG level
- **Development Server**: Flask's built-in development server on port 5000