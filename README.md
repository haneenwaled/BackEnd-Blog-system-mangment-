# 📝 Blog Management System API

A backend system built with **FastAPI** for managing a blogging platform with authentication, role-based access control, caching, logging, and testing.

---

## 🚀 Project Overview

This project is a RESTful API for a blog platform where users can:
- Create, update, delete, and view posts
- Add comments (including nested comments)
- Authenticate using JWT
- Access features based on roles (Admin, Author, Reader)

---

## 🛠️ Tech Stack

- FastAPI  
- SQLAlchemy  
- Pydantic  
- PostgreSQL / SQLite  
- Redis  
- JWT (PyJWT)  
- Pytest  
- Uvicorn  

---

## 📁 Project Structure

```text
app/
│── main.py
│
├── core/
│   ├── config.py
│   ├── database.py
│   ├── security.py
│   ├── logging.py
│
├── models/
│   ├── user.py
│   ├── post.py
│   ├── comment.py
│
├── schemas/
│   ├── user.py
│   ├── post.py
│   ├── comment.py
│
├── routes/
│   ├── auth.py
│   ├── posts.py
│   ├── comments.py
│   ├── users.py
│
├── services/
│   ├── auth_service.py
│   ├── post_service.py
│   ├── comment_service.py
│   ├── cache_service.py
│
├── middleware/
│   ├── auth_middleware.py
│   ├── logging_middleware.py
│
tests/
│── test_auth.py
│── test_posts.py
│── test_comments.py
