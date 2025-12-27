# BookLovers Platform

A social platform for book enthusiasts that enables users to discover books, join reading communities, and connect with fellow readers.

## 📋 Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Screenshots](#screenshots)
- [Technology Stack](#technology-stack)
- [Installation](#installation)
- [Project Structure](#project-structure)
- [Data Models](#data-models)
- [API Routes](#api-routes)
- [Configuration](#configuration)
- [Implementation Highlights](#implementation-highlights)
- [Contributing](#contributing)
- [License](#license)
- [Contact](#contact)

## 📚 Overview

BookLovers Platform is a comprehensive Django-based application designed for book lovers. The platform provides tools for managing personal libraries, participating in book clubs, engaging in discussions, and discovering new books within a vibrant community.

## ✨ Key Features

### 📖 Books
- **Book Catalog**: Browse and filter books by genre with advanced search capabilities
- **Detailed Book Information**: Access comprehensive metadata for each title
- **Author Tools**: Add, edit, and manage your own published books
- **Publication Control**: Easily publish or unpublish your works

### 👥 Book Clubs
- **Club Creation**: Start your own reading communities
- **In-Club Discussions**: Dedicated threads for thematic discussions
- **Threaded Messaging**: Reply-based communication system
- **Member Management**: Invite and manage club participants
- **Pinned Discussions**: Highlight important topics for easy reference

### 💬 Forums
- **Post Creation**: Share thoughts with customizable visibility settings (public/friends only)
- **Interactive Engagement**: Comment on posts and use the like/reaction system
- **Activity Feed**: Stay updated with community activity in real-time
- **User Profiles**: Personalized pages showcasing individual contributions

### 👤 User Management
- **User Registration & Authentication**: Secure account creation and login
- **Enhanced Profiles**: Customizable user profiles with photo uploads
- **Friendship System**: Send, accept, or decline friendship requests
- **Direct Messaging**: (In development) Private communication between users
- **Admin Feedback**: Submit suggestions and reports to platform administrators

## 📸 Screenshots

### Home Page & Dashboard
![Home Page](docs/screenshots/home.png)
*Main landing page with featured books, navigation menu, and quick access to main features*

### Book Catalog & Search
![Book Catalog](docs/screenshots/books-catalog.png)
*Browse all available books with genre filters, search functionality, and pagination*

### Book Details & Information
![Book Detail Page](docs/screenshots/book-detail.png)
*Comprehensive book information including title, author, genre, ISBN, and reader reviews*

### Book Clubs & Communities
![Book Clubs](docs/screenshots/clubs.png)
*View active book clubs, member list, ongoing discussions, and club details*

### Forum & Community Discussions
![Forums](docs/screenshots/forums.png)
*Community feed with user posts, comments, likes, and activity from followed users*

### User Profiles
![User Profile](docs/screenshots/profile.png)
*Customizable user profile showing reading history, friends list, and personal information*

## 🛠 Technology Stack

| Component | Technology |
|-----------|-----------|
| **Backend Framework** | Django 4.2 |
| **Database** | SQLite (development) / PostgreSQL (production) |
| **Frontend** | HTML5, CSS3, JavaScript, Bootstrap 5 |
| **Authentication** | Django Authentication System |
| **File Handling** | Pillow (image processing) |
| **Language** | Python 3.8+ |

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Git

### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd booklovers_platform
```

### Step 2: Create Virtual Environment
```bash
# Linux/macOS
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install django==4.2
pip install pillow
```

### Step 4: Configure Database
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 5: Create Superuser
```bash
python manage.py createsuperuser
```
Follow the prompts to create an admin account.

### Step 6: Run Development Server
```bash
python manage.py runserver
```
The application will be available at `http://127.0.0.1:8000/`

### Step 7: Load Initial Data (Optional)
```bash
python manage.py loaddata fixtures/*.json
```

## 📁 Project Structure

```
booklovers_platform/
├── books/                    # Book management application
├── clubs/                    # Book clubs and discussions
├── forums/                   # Forum and post management
├── users/                    # User profiles and social features
├── booklovers_platform/      # Project configuration and settings
├── templates/                # HTML templates
├── static/                   # CSS, JavaScript, images
├── media/                    # User-uploaded files
├── docs/
│   └── screenshots/          # Screenshot images for documentation
└── manage.py                 # Django management script
```

## 🗄️ Data Models

### Entity Relationship Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                            User                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ - id, username, email, password, is_active, date_joined │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
            │                           │                    │
            ▼                           ▼                    ▼
    ┌───────────────────┐    ┌──────────────────┐  ┌────────────────┐
    │   UserProfile     │    │     Author       │  │  Friendship    │
    │ - bio             │    │ - bio            │  │ - sender       │
    │ - location        │    │ - photo_url      │  │ - receiver     │
    │ - photo_url       │    │ - created_at     │  │ - status       │
    └───────────────────┘    └──────────────────┘  └────────────────┘
                                    │
                                    ▼
                            ┌──────────────┐
                            │    Book      │
                            │ - title      │
                            │ - author     │
                            │ - genre      │
                            │ - isbn       │
                            │ - is_published
                            └──────────────┘
                                    │
                                    ▼
                            ┌──────────────┐
                            │    Club      │
                            │ - name       │
                            │ - created_by │
                            │ - members    │
                            └──────────────┘
                                    │
                                    ▼
                            ┌──────────────────┐
                            │   Discussion     │
                            │ - club           │
                            │ - title          │
                            │ - author         │
                            │ - is_pinned      │
                            └──────────────────┘
                                    │
                                    ▼
                            ┌──────────────────┐
                            │    Message       │
                            │ - discussion     │
                            │ - author         │
                            │ - content        │
                            │ - created_at     │
                            └──────────────────┘
```

## 🌐 API Routes

### Users Module (`/users/`)
| Route | Purpose |
|-------|---------|
| `register/` | User registration |
| `login/` | User authentication |
| `profile/` | View and edit current user profile |
| `friends/` | Manage friendships |
| `feedback/` | Submit feedback to administrators |

### Books Module (`/books/`)
| Route | Purpose | Authentication |
|-------|---------|---|
| `/` | List all books with filters | No |
| `/my-books/` | View author's published books | Yes |
| `/add/` | Create new book | Yes (authors) |
| `/<id>/` | Book detail page | No |
| `/<id>/edit/` | Edit book information | Yes (author) |
| `/<id>/toggle-publish/` | Publish/unpublish book (AJAX) | Yes (author) |

### Clubs Module (`/clubs/`)
| Route | Purpose | Authentication |
|-------|---------|---|
| `/` | List all clubs | No |
| `/create/` | Create new club | Yes |
| `/my-clubs/` | View user's clubs | Yes |
| `/club/<id>/` | Club detail and discussions | No |
| `/join/<id>/` | Join a club | Yes |
| `/leave/<id>/` | Leave a club | Yes |
| `/notifications/` | Manage club notifications | Yes |

### Forums Module (`/forums/`)
| Route | Purpose | Authentication |
|-------|---------|---|
| `/` | Forum feed | No |
| `/create/` | Create new post | Yes |
| `/post/<id>/` | View post and comments | No |
| `/my-posts/` | User's posts | Yes |
| `/post/<id>/like/` | Like/unlike post (AJAX) | Yes |

### AJAX Endpoints
```
GET  /books/<id>/toggle-publish/      - Toggle book publication status
GET  /clubs/discussion/<id>/new-messages/ - Fetch new discussion messages
POST /clubs/discussion/<id>/pin/       - Pin/unpin discussion
POST /forums/post/<id>/like/           - Like/unlike post
```

## 🔧 Configuration

### Environment Settings (`settings.py`)

```python
# Security Settings
DEBUG = True  # Set to False in production
ALLOWED_HOSTS = ['localhost', '127.0.0.1']  # Add production domain
SECRET_KEY = '<your-secret-key>'  # Generate unique key for production

# Database Configuration
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# For production, use PostgreSQL:
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql',
#         'NAME': 'booklovers_db',
#         'USER': 'postgres',
#         'PASSWORD': '<password>',
#         'HOST': 'localhost',
#         'PORT': '5432',
#     }
# }
```

### Installed Apps
- `django.contrib.admin`
- `django.contrib.auth`
- `django.contrib.contenttypes`
- `django.contrib.sessions`
- `django.contrib.messages`
- `django.contrib.staticfiles`
- `books`
- `clubs`
- `forums`
- `users`

## 🛡️ Implementation Highlights

### Security
- **CSRF Protection**: Enabled on all state-changing requests
- **Authentication & Authorization**: Role-based access control using Django's user system
- **Password Validation**: Enforced password strength requirements
- **XSS Prevention**: Template auto-escaping enabled
- **SQL Injection Protection**: Django ORM parameterized queries

### Performance Optimization
- **Database Query Optimization**: Selective field retrieval and join optimization
- **Pagination**: Implemented on all list views to manage large datasets
- **Caching**: Foundation for Redis/Memcached integration
- **Static Files**: Minified CSS and JavaScript in production

### Scalability
- **Modular Architecture**: Each feature is an independent Django app
- **Database Flexibility**: Easy migration from SQLite to PostgreSQL/MySQL
- **Horizontal Scaling Ready**: Stateless design supports load balancing
- **API-First Approach**: AJAX endpoints enable future mobile app development

## 🤝 Contributing

We welcome contributions from the community. To contribute:

1. **Fork** the repository
2. **Create a feature branch**
   ```bash
   git checkout -b feature/YourFeatureName
   ```
3. **Commit your changes**
   ```bash
   git commit -m "Add detailed description of your changes"
   ```
4. **Push to your branch**
   ```bash
   git push origin feature/YourFeatureName
   ```
5. **Submit a Pull Request** with a clear description of changes

### Reporting Issues
- Create an issue in the repository for bugs or feature requests
- Use the in-app feedback form for user experience suggestions

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](./LICENSE) file for full details.

## 📞 Contact & Support

For questions, suggestions, or support:
- **GitHub Issues**: Create an issue in the repository
- **In-App Feedback**: Use the feedback form accessible from your profile
- **Email**: alena@gmail.com

---

**Last Updated**: December 2025
