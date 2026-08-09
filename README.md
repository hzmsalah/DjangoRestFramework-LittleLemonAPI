# LittleLemon API

This is the backend API for the (fictional) restaurant "Little Lemon" application, built using Django and Django REST Framework. It provides complete user management, authentication, role-based access control, and restaurant ordering functionality.

Graded Project for Meta's [API's](https://www.coursera.org/learn/apis?specialization=meta-full-stack-developer) course on Coursera.

## Features

- **User Authentication:** Registration, login, and token-based authentication handled via Djoser.
- **Role-Based Access Control:** Three user roles exist with varying permissions:
  - **Managers:** Full control over menu items, user roles, and order management.
  - **Delivery Crew:** Can view assigned orders and update their delivery status.
  - **Customers:** Can browse menu items, add items to their cart, and place orders.
- **Filtering & Ordering:** Menu items can be filtered by category and ordered by price.
- **Cart Management:** Authenticated users can manage their shopping cart.
- **Order Processing:** Carts are converted into orders, which are assigned to delivery crew members.

## Tech Stack

- Python
- Django
- Django REST Framework
- Djoser (for authentication)
- SQLite (default database)

## Setup and Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repository-url>
   cd LittleLemon
   ```

2. **Set up a virtual environment (optional but recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```

3. **Install dependencies:**
   Make sure you have Django, Django REST Framework, and Djoser installed. You can install them via pip:
   ```bash
   pip install django djangorestframework djoser
   ```
   *(If you have a `requirements.txt`, run `pip install -r requirements.txt` instead)*

4. **Apply database migrations:**
   ```bash
   python manage.py migrate
   ```

5. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

## API Endpoints

The API is served under the `/api/` base path. Authentication endpoints are provided by Djoser.

### Authentication (Djoser)
- `POST /api/users/` - Register a new user
- `POST /api/token/login/` - Obtain auth token (Login)
- `POST /api/token/logout/` - Destroy auth token (Logout)

### Menu & Categories
- `GET /api/categories/` - List all categories (Public/Authenticated)
- `POST /api/categories/` - Create a category (Managers only)
- `GET /api/menu-items/` - List menu items. Supports query parameters:
  - `?category=<category_name>` for filtering
  - `?ordering=price` for sorting
- `POST /api/menu-items/` - Add a menu item (Managers only)
- `GET, PUT, PATCH, DELETE /api/menu-items/<int:pk>` - Retrieve, update, or delete a single menu item (Managers only for modification)

### User Groups & Roles (Managers Only)
- `GET, POST /api/groups/manager/users` - List or add users to the Manager group
- `DELETE /api/groups/manager/users/<int:pk>` - Remove a user from the Manager group
- `GET, POST /api/groups/delivery-crew/users` - List or add users to the Delivery Crew group
- `DELETE /api/groups/delivery-crew/users/<int:pk>` - Remove a user from the Delivery Crew group

### Cart Management (Customers)
- `GET /api/cart/menu-items` - View current user's cart
- `POST /api/cart/menu-items` - Add item to cart
- `DELETE /api/cart/menu-items` - Flush all items from the cart

### Order Management
- `GET /api/orders/` - List orders (Customers see their own, Delivery crew see assigned, Managers see all)
- `POST /api/orders/` - Place an order (Customers only; creates an order from the current cart items)
- `GET, PUT, PATCH, DELETE /api/orders/<int:pk>` - Manage specific order (Role dependent permissions; Delivery Crew can update status, Managers have full control)

## License

This project is open-source and available under the [MIT License](LICENSE).
