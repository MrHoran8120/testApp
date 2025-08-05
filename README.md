# Library Management System PWA

A simple Progressive Web App (PWA) for managing a library system built with Flask and SQLite.

## Features

- **Dashboard**: Overview of library statistics and recent activity
- **Book Management**: Add, view, and track books
- **Borrower Management**: Manage library members
- **Borrowing System**: Borrow and return books with due date tracking
- **Progressive Web App**: Installable on mobile devices and desktops
- **Offline Support**: Basic offline functionality through service worker

## Technologies Used

- **Backend**: Flask (Python)
- **Database**: SQLite
- **Frontend**: Bootstrap 5, HTML5, CSS3, JavaScript
- **PWA Features**: Service Worker, Web App Manifest

## Installation

1. **Clone or download the project**

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # source venv/bin/activate  # On macOS/Linux
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**:
   ```bash
   python app.py
   ```

5. **Open your browser** and navigate to `http://localhost:5000`

## Usage

### First Time Setup
The application will automatically create a SQLite database with sample data on first run.

### Main Features

1. **Dashboard**: View library statistics and recent borrowing activity
2. **Books**: Add new books and view all books in the library
3. **Borrowers**: Register new borrowers and manage existing ones
4. **Borrow**: Process book borrowing with automatic due date calculation
5. **Return**: Return borrowed books and track overdue items

### PWA Installation

- On mobile devices: Use the browser's "Add to Home Screen" option
- On desktop: Look for the install prompt or use the browser's install option
- The app will work offline for basic viewing after installation

## Database Schema

The application uses three main tables:

- **books**: Store book information (title, author, ISBN, availability)
- **borrowers**: Store borrower information (name, email, phone)
- **borrowing_records**: Track borrowing history and current loans

## Features Overview

### Library Management
- Add and track books
- Manage borrower information
- Process borrowing and returns
- Track due dates and overdue items

### PWA Features
- Installable on devices
- Offline capability
- Responsive design
- App-like experience

### User Interface
- Clean, modern Bootstrap design
- Mobile-responsive layout
- Intuitive navigation
- Real-time status updates

## Development

The project structure:
```
testApp/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── library.db         # SQLite database (created automatically)
├── templates/          # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── books.html
│   ├── borrowers.html
│   ├── borrow.html
│   └── return.html
└── static/            # Static files
    ├── sw.js          # Service Worker
    ├── style.css      # Custom CSS
    ├── icon-192x192.svg
    └── icon-512x512.svg
```

## Contributing

Feel free to fork this project and submit pull requests for any improvements.

## License

This project is open source and available under the MIT License.
