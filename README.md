# AWS-Based Blog/News Dashboard Web Application

This repository contains the source code for a Flask-based Blog/News Dashboard deployed on Amazon Web Services (AWS). The system supports two roles: **Admin** and **User**, with features for creating, managing, and viewing news posts.

## Features

### Admin
- Login with username/password
- Create news posts with category, content, and image upload
- Update and delete only their own posts
- View a table of all posts they created

### User
- Register and log in
- View all published news posts
- Filter posts by category
- View detailed news content with associated images

## Technologies Used

- **Backend:** Python, Flask, Jinja2 Templates
- **Database:** MySQL (AWS RDS)
- **Cloud:** AWS EC2, AWS RDS, AWS Application Load Balancer, VPC, Security Groups
- **Frontend:** HTML, CSS
- **Session Management:** Flask sessions

## Database Schema

The database consists of two main tables:

```sql
CREATE TABLE register (
  username VARCHAR(30) PRIMARY KEY,
  password VARCHAR(30),
  contact VARCHAR(12),
  email VARCHAR(30),
  address VARCHAR(40),
  usertype VARCHAR(30)
);

CREATE TABLE post (
  post_id INT PRIMARY KEY,
  post_title VARCHAR(350),
  news_category VARCHAR(150),
  content VARCHAR(3000),
  post_date VARCHAR(30),
  admin_name VARCHAR(50)
);
