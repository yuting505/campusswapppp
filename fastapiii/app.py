from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from typing import Optional
import pymysql

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key="stationery_shop_secret_key")

templates = Jinja2Templates(directory="templates")

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,           
    "user": "root",
    "password": "",             
    "database": "campusswap",      
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor
}
def get_db():
    conn = pymysql.connect(**DB_CONFIG)
    try:
        yield conn
    finally:
        conn.close()

ADMIN_INVITE_CODE = "1111"

@app.get("/")
def index(
    request: Request,
    q: Optional[str] = None,
    category: Optional[str] = None,
    dept: Optional[str] = None, 
    conn=Depends(get_db)
):
    cursor = conn.cursor()
    sql = "SELECT * FROM product"
    conditions = []
    params = []
    if q and q.strip():
        keyword = f"%{q.strip()}%"
        conditions.append("(name LIKE %s OR description LIKE %s OR course_code LIKE %s OR professor LIKE %s)")
        params.extend([keyword, keyword, keyword, keyword])
    if category and category.strip():
        conditions.append("category = %s")
        params.append(category.strip())
    if dept and dept.strip():
        conditions.append("department = %s")
        params.append(dept.strip())
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY product_id DESC"

    cursor.execute(sql, params)
    products = cursor.fetchall()
    cursor.execute(
        "SELECT DISTINCT category FROM product WHERE category IS NOT NULL AND category <> '' ORDER BY category"
    )
    categories = cursor.fetchall()
    cursor.execute(
        "SELECT DISTINCT department FROM product WHERE department IS NOT NULL AND department <> '' ORDER BY department"
    )
    departments = cursor.fetchall()
    announcements = []
    try:
        cursor.execute("SELECT title, content FROM announcements ORDER BY announcement_id DESC LIMIT 5")
        announcements = cursor.fetchall()
    except Exception:
        announcements = []
    username = request.session.get("username")
    role = request.session.get("role")
    return templates.TemplateResponse(
        "index.html", 
        {
            "request": request,
            "products": products,
            "categories": categories,
            "departments": departments, 
            "announcements": announcements, 
            "q": q,
            "selected_category": category,
            "selected_dept": dept, 
            "username": username,
            "role": role
        }
    )

@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
def login(
    request: Request, 
    username: str = Form(...), 
    password: str = Form(...), 
    conn=Depends(get_db)
):
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM user WHERE username = %s AND password = %s", (username.strip(), password.strip()))
    user = cursor.fetchone()
    if user:
        request.session["user_id"] = user["user_id"]
        request.session["username"] = user["username"]
        request.session["role"] = user["role"]
        if user["role"] == "admin":
            return RedirectResponse(url="/admin/products", status_code=303)
        return RedirectResponse(url="/", status_code=303)
    return RedirectResponse(url="/login?error=auth_failed", status_code=303)

@app.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@app.post("/register")
def register(
    username: str = Form(...), 
    password: str = Form(...), 
    email: str = Form(...), 
    role: str = Form("user"), 
    invite_code: Optional[str] = Form(""), 
    conn=Depends(get_db)
):
    if role == "admin" and invite_code.strip() != ADMIN_INVITE_CODE:
        return RedirectResponse(url="/register?error=invalid_invite_code", status_code=303)
        
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO user (username, password, email, role) VALUES (%s, %s, %s, %s)", 
        (username.strip(), password.strip(), email.strip(), role)
    )
    conn.commit()
    return RedirectResponse(url="/login?msg=registered", status_code=303)

@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)

@app.get("/store")
def store_page(
    request: Request,
    seller_id: Optional[int] = None,
    product_id: Optional[int] = None,
    conn=Depends(get_db)
):
    cursor = conn.cursor()

    if seller_id is None:
        cursor.execute("SELECT user_id, username, email, role FROM user WHERE role = 'admin' ORDER BY user_id ASC LIMIT 1")
        seller = cursor.fetchone()
        if not seller:
            raise HTTPException(status_code=404, detail="No seller found")
        seller_id = seller["user_id"]
    else:
        cursor.execute("SELECT user_id, username, email, role FROM user WHERE user_id = %s", (seller_id,))
        seller = cursor.fetchone()
        if not seller:
            raise HTTPException(status_code=404, detail="Seller not found")

    cursor.execute("SELECT * FROM product WHERE user_id = %s ORDER BY product_id DESC", (seller_id,))
    seller_products = cursor.fetchall()

    cursor.execute("SELECT COALESCE(AVG(rating), 0) AS avg_rating, COUNT(*) AS total_reviews FROM seller_review WHERE seller_id = %s", (seller_id,))
    rating_summary = cursor.fetchone()

    cursor.execute(
        "SELECT r.*, u.username FROM seller_review r "
        "LEFT JOIN user u ON u.user_id = r.user_id "
        "WHERE r.seller_id = %s "
        "ORDER BY r.created_at DESC",
        (seller_id,)
    )
    reviews = cursor.fetchall()

    selected_product = None
    if product_id:
        cursor.execute(
            "SELECT * FROM product WHERE product_id = %s",
            (product_id,)
        )
        p = cursor.fetchone()
        if p and p.get("user_id") == seller_id:
            selected_product = p

    return templates.TemplateResponse("store.html", {
        "request": request,
        "seller": seller,
        "seller_products": seller_products,
        "rating_summary": rating_summary,
        "reviews": reviews,
        "selected_product": selected_product,
        "username": request.session.get("username"),
        "role": request.session.get("role"),
        "current_user_id": request.session.get("user_id"),
        "seller_id": seller_id
    })

@app.post("/store/review")
def submit_contact_review(
    request: Request,
    seller_id: int = Form(...),
    product_id: Optional[int] = Form(None),
    rating: int = Form(...),
    comment: str = Form(...),
    conn=Depends(get_db)
):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)

    if rating < 1:
        rating = 1
    if rating > 5:
        rating = 5

    cursor = conn.cursor()
    if user_id == seller_id:
        return RedirectResponse(url=f"/store?seller_id={seller_id}&msg=cannot_review_self", status_code=303)

    cursor.execute(
        "INSERT INTO seller_review (user_id, seller_id, rating, comment) VALUES (%s, %s, %s, %s)",
        (user_id, seller_id, rating, comment.strip())
    )
    conn.commit()
    return RedirectResponse(url=f"/store?seller_id={seller_id}&msg=review_sent", status_code=303)

@app.get("/admin/products")
def admin_products(request: Request, conn=Depends(get_db)):
    if request.session.get("role") != "admin":
        return RedirectResponse(url="/", status_code=303)
        
    current_seller_id = request.session.get("user_id")
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM product WHERE user_id = %s ORDER BY product_id DESC", (current_seller_id,))
    products = cursor.fetchall()
    
    return templates.TemplateResponse(
        "admin_products.html", 
        {
            "request": request, 
            "products": products,
            "username": request.session.get("username"),
            "role": request.session.get("role")
        }
    )

@app.post("/admin/products/add")
def admin_add_product(
    request: Request,
    name: str = Form(...),
    description: str = Form(""),       
    price: int = Form(0),
    stock: int = Form(0),
    category: str = Form(""),          
    course_code: str = Form(""),
    professor: str = Form(""),
    meet_location: str = Form(""),
    p_condition: str = Form("全新"),   
    department: str = Form(""),
    conn=Depends(get_db)
):
    if request.session.get("role") != "admin": 
        return RedirectResponse(url="/", status_code=303)
    cursor = conn.cursor()
    owner_id = request.session.get("user_id")
    sql = """
        INSERT INTO product 
        (name, description, price, stock, category, user_id, course_code, professor, meet_location, p_condition, department) 
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    cursor.execute(
        sql, 
        (
            name.strip(), description.strip(), price, stock, category.strip(), owner_id,
            course_code.strip() if course_code else "",
            professor.strip() if professor else "",
            meet_location.strip() if meet_location else "",
            p_condition.strip() if p_condition else "全新",
            department.strip() if department else ""
        )
    )
    conn.commit()
    return RedirectResponse(url="/admin/products?msg=added", status_code=303)

@app.post("/admin/products/{product_id}/update")
def admin_update_product(
    product_id: int,
    request: Request,
    name: str = Form(...),
    description: str = Form(""),
    price: int = Form(0),
    stock: int = Form(0),
    category: str = Form(""),
    conn=Depends(get_db)
):
    if request.session.get("role") != "admin": 
        return RedirectResponse(url="/", status_code=303)
        
    cursor = conn.cursor()
    sql = """
        UPDATE product 
        SET name=%s, description=%s, price=%s, stock=%s, category=%s 
        WHERE product_id=%s
    """
    cursor.execute(sql, (name.strip(), description.strip(), price, stock, category.strip(), product_id))
    conn.commit()
    return RedirectResponse(url="/admin/products?msg=updated", status_code=303)

@app.post("/admin/products/{product_id}/delete")
def admin_delete_product(product_id: int, request: Request, conn=Depends(get_db)):
    if request.session.get("role") != "admin": 
        return RedirectResponse(url="/", status_code=303)
        
    current_seller_id = request.session.get("user_id") 
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) AS total FROM product WHERE product_id = %s AND user_id = %s", (product_id, current_seller_id))
    check = cursor.fetchone()
    
    if check["total"] == 0:
        return RedirectResponse(url="/admin/products?error=unauthorized", status_code=303)
    cursor.execute("DELETE FROM product WHERE product_id = %s", (product_id,))
    conn.commit()
    return RedirectResponse(url="/admin/products?msg=deleted", status_code=303)


@app.get("/admin/announcements")
def admin_announcements_page(request: Request):
    if request.session.get("role") != "admin": 
        return RedirectResponse(url="/", status_code=303)
        
    return templates.TemplateResponse(
        "admin_announcements.html", 
        {
            "request": request,
            "username": request.session.get("username"),
            "role": request.session.get("role")
        }
    )

@app.post("/admin/announcements/add")
def admin_add_announcement(
    request: Request, 
    title: str = Form(...), 
    content: str = Form(...), 
    conn=Depends(get_db)
):
    if request.session.get("role") != "admin": 
        return RedirectResponse(url="/", status_code=303)
        
    cursor = conn.cursor()
    cursor.execute("INSERT INTO announcements (title, content) VALUES (%s, %s)", (title.strip(), content.strip()))
    conn.commit()
    return RedirectResponse(url="/?msg=announcement_success", status_code=303)


@app.get("/cart")
def cart(request: Request, conn=Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
        
    cursor = conn.cursor()
    cursor.execute("""
        SELECT ci.cart_item_id, ci.quantity, p.name, p.price, p.stock, (ci.quantity * p.price) AS subtotal
        FROM cart c
        JOIN cart_item ci ON ci.cart_id = c.cart_id
        JOIN product p ON p.product_id = ci.product_id
        WHERE c.user_id = %s
    """, (user_id,))
    items = cursor.fetchall()
    
    total = sum(item["subtotal"] for item in items)
    
    return templates.TemplateResponse(
        "cart.html", 
        {
            "request": request, 
            "items": items, 
            "total": total,
            "username": request.session.get("username"),
            "role": request.session.get("role")
        }
    )

@app.post("/add_to_cart/{product_id}")
def add_to_cart(
    product_id: int, 
    request: Request, 
    quantity: int = Form(1), 
    conn=Depends(get_db)
):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    cursor = conn.cursor()
    cursor.execute("SELECT stock, name FROM product WHERE product_id = %s", (product_id,))
    product = cursor.fetchone()
    if quantity > product["stock"]:
        return RedirectResponse(url="/?error=low_stock", status_code=303)
    cursor.execute("SELECT cart_id FROM cart WHERE user_id = %s", (user_id,))
    existing_cart = cursor.fetchone()
    cart_id = existing_cart["cart_id"] if existing_cart else None
    
    if not cart_id:
        cursor.execute("INSERT INTO cart (user_id) VALUES (%s)", (user_id,))
        conn.commit()
        cart_id = cursor.lastrowid
    cursor.execute("SELECT cart_item_id, quantity FROM cart_item WHERE cart_id = %s AND product_id = %s", (cart_id, product_id))
    existing_item = cursor.fetchone()
    if existing_item:
        cursor.execute("UPDATE cart_item SET quantity = quantity + %s WHERE cart_item_id = %s", (quantity, existing_item["cart_item_id"]))
    else:
        cursor.execute("INSERT INTO cart_item (cart_id, product_id, quantity) VALUES (%s, %s, %s)", (cart_id, product_id, quantity))
    conn.commit()
    return RedirectResponse(url="/cart", status_code=303)

@app.post("/cart/update/{cart_item_id}")
def update_cart_item(
    cart_item_id: int, 
    quantity: int = Form(1), 
    conn=Depends(get_db)
):
    cursor = conn.cursor()
    if quantity <= 0:
        cursor.execute("DELETE FROM cart_item WHERE cart_item_id = %s", (cart_item_id,))
    else:
        cursor.execute("UPDATE cart_item SET quantity = %s WHERE cart_item_id = %s", (quantity, cart_item_id))
        
    conn.commit()
    return RedirectResponse(url="/cart", status_code=303)

@app.post("/cart/remove/{cart_item_id}")
def remove_from_cart(cart_item_id: int, conn=Depends(get_db)):
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cart_item WHERE cart_item_id = %s", (cart_item_id,))
    conn.commit()
    return RedirectResponse(url="/cart", status_code=303)

@app.post("/checkout")
def checkout(request: Request, conn=Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT ci.quantity, p.product_id, p.price
        FROM cart c
        JOIN cart_item ci ON ci.cart_id = c.cart_id
        JOIN product p ON p.product_id = ci.product_id
        WHERE c.user_id = %s
    """, (user_id,))
    items = cursor.fetchall()
    if items:
        total_amount = sum(item["quantity"] * item["price"] for item in items)
        cursor.execute("INSERT INTO orders (user_id, total_price) VALUES (%s, %s)", (user_id, total_amount))
        order_id = cursor.lastrowid
        for item in items:
            cursor.execute(
                "INSERT INTO order_item (orders_id, product_id, price, quantity, status) VALUES (%s, %s, %s, %s, '待付款')", 
                (order_id, item["product_id"], item["price"], item["quantity"])
            )
            cursor.execute("UPDATE product SET stock = stock - %s WHERE product_id = %s", (item["quantity"], item["product_id"]))
            
        cursor.execute("DELETE ci FROM cart_item ci JOIN cart c ON c.cart_id = ci.cart_id WHERE c.user_id = %s", (user_id,))
        conn.commit()
    return RedirectResponse(url="/orders", status_code=303)


@app.get("/orders")
def orders(request: Request, conn=Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id: 
        return RedirectResponse(url="/login", status_code=303)
        
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders WHERE user_id = %s ORDER BY orders_id DESC", (user_id,))
    user_orders = cursor.fetchall()
    
    for order in user_orders:
        cursor.execute("""
            SELECT oi.order_item_id, oi.quantity, oi.price AS unit_price, oi.product_id, oi.status, p.name AS product_name 
            FROM order_item oi
            LEFT JOIN product p ON p.product_id = oi.product_id
            WHERE oi.orders_id = %s
            ORDER BY oi.order_item_id
        """, (order["orders_id"],))
        order["line_items"] = cursor.fetchall()
        
        order["status_label"] = order["line_items"][0]["status"] if order["line_items"] else "無狀態"
        order["total_amount"] = order["total_price"]
        
    return templates.TemplateResponse(
        "orders.html", 
        {
            "request": request, 
            "orders": user_orders, 
            "is_admin": False,
            "username": request.session.get("username"),
            "role": request.session.get("role")
        }
    )

@app.post("/orders/{order_id}/pay")
def pay_order(order_id: int, request: Request, conn=Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
        
    cursor = conn.cursor()
    cursor.execute("UPDATE order_item SET status = '已付款' WHERE orders_id = %s", (order_id,))
    conn.commit()
    
    return RedirectResponse(url="/orders?msg=paid", status_code=303)


@app.get("/admin/orders")
def admin_orders(request: Request, conn=Depends(get_db)):
    if request.session.get("role") != "admin": 
        return RedirectResponse(url="/", status_code=303)
    current_seller_id = request.session.get("user_id")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT DISTINCT o.*, u.username 
        FROM orders o 
        JOIN user u ON u.user_id = o.user_id
        JOIN order_item oi ON oi.orders_id = o.orders_id
        JOIN product p ON p.product_id = oi.product_id
        WHERE p.user_id = %s
        ORDER BY o.orders_id DESC
    """, (current_seller_id,))
    all_orders = cursor.fetchall()
    for order in all_orders:
        cursor.execute("""
            SELECT oi.order_item_id, oi.quantity, oi.price AS unit_price, oi.product_id, oi.status, p.name AS product_name 
            FROM order_item oi
            LEFT JOIN product p ON p.product_id = oi.product_id
            WHERE oi.orders_id = %s AND p.user_id = %s
            ORDER BY oi.order_item_id
        """, (order["orders_id"], current_seller_id))
        order["line_items"] = cursor.fetchall()
        order["status_label"] = order["line_items"][0]["status"] if order["line_items"] else "無狀態"
        order["total_amount"] = order["total_price"]
    return templates.TemplateResponse(
        "orders.html", 
        {
            "request": request, 
            "orders": all_orders, 
            "is_admin": True,
            "username": request.session.get("username"),
            "role": request.session.get("role")
        }
    )

@app.post("/admin/orders/item/{order_item_id}/ship")
def ship_order_item(order_item_id: int, request: Request, conn=Depends(get_db)):
    if request.session.get("role") != "admin": 
        return RedirectResponse(url="/", status_code=303)

    current_seller_id = request.session.get("user_id")
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT COUNT(*) AS c 
        FROM order_item oi
        JOIN product p ON p.product_id = oi.product_id
        WHERE oi.order_item_id = %s AND p.user_id = %s
    """, (order_item_id, current_seller_id))
    check = cursor.fetchone()
    
    if check["c"] == 0:
        return RedirectResponse(url="/admin/orders?error=unauthorized", status_code=303)

    cursor.execute("UPDATE order_item SET status = '已出貨' WHERE order_item_id = %s", (order_item_id,))
    conn.commit()
    
    return RedirectResponse(url="/admin/orders?msg=shipped", status_code=303)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)