import os
import secrets
import hashlib
import time
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import parseaddr
from functools import wraps

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_connection

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is missing. Add it to your .env file.")
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")


def send_restock_email(recipient, product_name, variant_label, quantity):
    """Send a restock message. SMTP credentials are read only from .env."""
    host = os.getenv("SMTP_HOST", "").strip()
    username = os.getenv("SMTP_USERNAME", "").strip()
    password = os.getenv("SMTP_PASSWORD", "")
    sender = os.getenv("SMTP_FROM", username).strip()
    port = int(os.getenv("SMTP_PORT", "587"))
    if not all((host, username, password, sender)):
        raise RuntimeError("SMTP is not configured. Set SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD and SMTP_FROM in .env.")

    message = EmailMessage()
    message["Subject"] = f"{product_name} is back in stock at TechWorld"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(
        f"Good news!\n\n{product_name} ({variant_label}) is available again at TechWorld. "
        f"Current available quantity: {quantity}.\n\nVisit TechWorld to place your order."
    )
    context = ssl.create_default_context()
    with smtplib.SMTP(host, port, timeout=20) as smtp:
        smtp.ehlo()
        smtp.starttls(context=context)
        smtp.ehlo()
        smtp.login(username, password)
        smtp.send_message(message)


def send_password_reset_code(recipient, code):
    host = os.getenv("SMTP_HOST", "").strip()
    username = os.getenv("SMTP_USERNAME", "").strip()
    password = os.getenv("SMTP_PASSWORD", "")
    sender = os.getenv("SMTP_FROM", username).strip()
    port = int(os.getenv("SMTP_PORT", "587"))
    if not all((host, username, password, sender)):
        raise RuntimeError("SMTP is not configured")
    message = EmailMessage()
    message["Subject"] = "Your TechWorld password reset code"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(f"Your TechWorld verification code is {code}. It expires in 10 minutes. If you did not request this, ignore this email.")
    with smtplib.SMTP(host, port, timeout=20) as smtp:
        smtp.ehlo(); smtp.starttls(context=ssl.create_default_context()); smtp.ehlo()
        smtp.login(username, password); smtp.send_message(message)


def valid_email(value):
    value = (value or "").strip()
    if len(value) > 254 or "\r" in value or "\n" in value:
        return False
    parsed_name, parsed_email = parseaddr(value)
    return parsed_email == value and "@" in value and "." in value.rsplit("@", 1)[-1]


def close_db(cursor=None, connection=None):
    if cursor:
        cursor.close()
    if connection:
        connection.close()


def stock_status(quantity):
    quantity = int(quantity or 0)
    if quantity == 0:
        return "Out of Stock"
    if quantity <= 3:
        return "Low in Stock"
    return "In Stock"


def ensure_cart_token():
    if not session.get("cart_token"):
        session["cart_token"] = secrets.token_urlsafe(32)
    return session["cart_token"]


def get_or_create_cart(cursor):
    user_id = session.get("user_id")
    token = ensure_cart_token()

    if user_id:
        cursor.execute("""
            SELECT TOP 1 CartID
            FROM dbo.Cart WITH (UPDLOCK, HOLDLOCK)
            WHERE UserID = ? AND CartStatus = 'Active'
            ORDER BY UpdatedAt DESC, CartID DESC
        """, (user_id,))
    else:
        cursor.execute("""
            SELECT TOP 1 CartID
            FROM dbo.Cart WITH (UPDLOCK, HOLDLOCK)
            WHERE SessionToken = ? AND UserID IS NULL AND CartStatus = 'Active'
            ORDER BY UpdatedAt DESC, CartID DESC
        """, (token,))

    row = cursor.fetchone()
    if row:
        return row.CartID

    cursor.execute("""
        INSERT INTO dbo.Cart (UserID, SessionToken, CartStatus, CreatedAt, UpdatedAt)
        OUTPUT INSERTED.CartID
        VALUES (?, ?, 'Active', SYSDATETIME(), SYSDATETIME())
    """, (user_id, token))
    return cursor.fetchone().CartID


def current_cart_id(cursor, create=False):
    user_id = session.get("user_id")
    token = session.get("cart_token")
    if user_id:
        cursor.execute("""
            SELECT TOP 1 CartID FROM dbo.Cart
            WHERE UserID = ? AND CartStatus = 'Active'
            ORDER BY UpdatedAt DESC, CartID DESC
        """, (user_id,))
    elif token:
        cursor.execute("""
            SELECT TOP 1 CartID FROM dbo.Cart
            WHERE SessionToken = ? AND UserID IS NULL AND CartStatus = 'Active'
            ORDER BY UpdatedAt DESC, CartID DESC
        """, (token,))
    else:
        return get_or_create_cart(cursor) if create else None
    row = cursor.fetchone()
    return row.CartID if row else (get_or_create_cart(cursor) if create else None)


def safe_local_next(value):
    value = (value or "").strip()
    if not value.startswith("/") or value.startswith("//") or "\\" in value:
        return None
    return value


def merge_guest_cart(connection, user_id, guest_token):
    """Attach/merge an anonymous cart after login without losing its items."""
    if not guest_token:
        return
    cursor = connection.cursor()
    try:
        cursor.execute("""
            SELECT TOP 1 CartID FROM dbo.Cart WITH (UPDLOCK, HOLDLOCK)
            WHERE SessionToken=? AND UserID IS NULL AND CartStatus='Active'
            ORDER BY UpdatedAt DESC, CartID DESC
        """, (guest_token,))
        guest = cursor.fetchone()
        if not guest:
            return
        guest_cart_id = int(guest.CartID)
        cursor.execute("""
            SELECT TOP 1 CartID FROM dbo.Cart WITH (UPDLOCK, HOLDLOCK)
            WHERE UserID=? AND CartStatus='Active'
            ORDER BY UpdatedAt DESC, CartID DESC
        """, (user_id,))
        user_cart = cursor.fetchone()
        if not user_cart:
            cursor.execute("SELECT CartItemID,VariantID,Quantity FROM dbo.CartItem WHERE CartID=?", (guest_cart_id,))
            for item in cursor.fetchall():
                cursor.execute("SELECT StockQuantity FROM dbo.ProductVariant WHERE VariantID=? AND IsActive=1", (item.VariantID,))
                stock_row = cursor.fetchone()
                available = int(stock_row.StockQuantity or 0) if stock_row else 0
                if available <= 0:
                    cursor.execute("DELETE FROM dbo.CartItem WHERE CartItemID=?", (item.CartItemID,))
                elif int(item.Quantity) > available:
                    cursor.execute("UPDATE dbo.CartItem SET Quantity=? WHERE CartItemID=?", (available,item.CartItemID))
            cursor.execute("UPDATE dbo.Cart SET UserID=?, SessionToken=NULL, UpdatedAt=SYSDATETIME() WHERE CartID=?",
                           (user_id, guest_cart_id))
            return
        user_cart_id = int(user_cart.CartID)
        cursor.execute("""
            SELECT VariantID, Quantity FROM dbo.CartItem WITH (UPDLOCK, HOLDLOCK)
            WHERE CartID=?
        """, (guest_cart_id,))
        for item in cursor.fetchall():
            variant_id, guest_qty = int(item.VariantID), int(item.Quantity)
            cursor.execute("""
                SELECT StockQuantity FROM dbo.ProductVariant WHERE VariantID=? AND IsActive=1
            """, (variant_id,))
            stock_row = cursor.fetchone()
            stock = int(stock_row.StockQuantity or 0) if stock_row else 0
            if stock <= 0:
                continue
            cursor.execute("SELECT CartItemID, Quantity FROM dbo.CartItem WITH (UPDLOCK, HOLDLOCK) WHERE CartID=? AND VariantID=?",
                           (user_cart_id, variant_id))
            existing = cursor.fetchone()
            merged_qty = min(stock, guest_qty + (int(existing.Quantity) if existing else 0))
            if existing:
                cursor.execute("UPDATE dbo.CartItem SET Quantity=? WHERE CartItemID=?", (merged_qty, existing.CartItemID))
            else:
                cursor.execute("INSERT INTO dbo.CartItem (CartID, VariantID, Quantity, AddedAt) VALUES (?, ?, ?, SYSDATETIME())",
                               (user_cart_id, variant_id, merged_qty))
        cursor.execute("DELETE FROM dbo.CartItem WHERE CartID=?", (guest_cart_id,))
        cursor.execute("UPDATE dbo.Cart SET CartStatus='Abandoned', UpdatedAt=SYSDATETIME() WHERE CartID=?", (guest_cart_id,))
        cursor.execute("UPDATE dbo.Cart SET UpdatedAt=SYSDATETIME() WHERE CartID=?", (user_cart_id,))
    finally:
        cursor.close()


def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Please log in with an administrator account.", "error")
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    return wrapper


def customer_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if session.get("role") != "customer":
            flash("Please log in with a customer account to continue.", "error")
            return redirect(url_for("login", next=request.full_path.rstrip("?")))
        return func(*args, **kwargs)
    return wrapper


@app.context_processor
def inject_navigation_data():
    return {"current_user": session.get("name"), "current_role": session.get("role"), "is_authenticated": bool(session.get("user_id"))}


@app.route("/")
def index():
    new_customer_offer = False
    if session.get("user_id") and session.get("role") == "customer":
        connection = cursor = None
        try:
            connection = get_connection(); cursor = connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM dbo.Orders WHERE UserID=? AND OrderStatus NOT IN ('Cancelled','Returned')", (session["user_id"],))
            new_customer_offer = int(cursor.fetchone()[0] or 0) == 0
        except Exception:
            app.logger.exception("Could not check first-order offer eligibility")
        finally:
            close_db(cursor, connection)
    return render_template("index.html", page_mode="home", new_customer_offer=new_customer_offer)


@app.route("/products")
def products_page():
    return render_template("index.html", page_mode="products", page_title="Our Products",
                           page_description="Explore our electronics collection.")


@app.route("/special-deals")
def special_deals():
    return render_template("index.html", page_mode="deals", page_title="Special Deals",
                           page_description="Explore products with verified catalog discounts.")


@app.route("/top-rated")
def top_rated_page():
    return render_template("index.html", page_mode="rated", page_title="Top Rated",
                           page_description="Discover highly rated products from customer reviews.")


@app.route("/smartphones")
def smartphones_page():
    return render_template("index.html", page_mode="smartphones", page_title="Latest Smartphones",
                           page_description="Explore smartphones from Samsung, Xiaomi and more.")


@app.route("/support")
def support_page():
    return redirect("https://wa.me/201019548487?text=Hello%20TechWorld%2C%20I%20need%20help.")


@app.route("/wishlist")
def wishlist_page():
    return render_template("index.html", page_mode="wishlist", page_title="My Wishlist")


@app.route("/compare")
def compare_page():
    return render_template("index.html", page_mode="compare", page_title="Compare Products")


@app.route("/login", methods=["GET", "POST"])
def login():
    next_url = safe_local_next(request.values.get("next"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not email or not password:
            flash("Please enter your email and password.", "error")
            return redirect(url_for("login", next=next_url) if next_url else url_for("login"))

        connection = cursor = None
        guest_token = session.get("cart_token")
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                SELECT UserID, FullName, Email, PasswordHash, Role
                FROM dbo.[User]
                WHERE LOWER(Email) = ? AND IsActive = 1
            """, (email,))
            user = cursor.fetchone()
            if not user or not check_password_hash(user.PasswordHash, password):
                flash("The email or password is incorrect.", "error")
                return redirect(url_for("login", next=next_url) if next_url else url_for("login"))
            role = (user.Role or "").strip().lower()
            if role not in ("admin", "customer"):
                flash("This account has an unsupported role.", "error")
                return redirect(url_for("login"))

            merge_guest_cart(connection, int(user.UserID), guest_token)
            connection.commit()
            session.clear()
            session["user_id"] = int(user.UserID)
            session["name"] = user.FullName
            session["email"] = user.Email
            session["role"] = role
            session["cart_token"] = secrets.token_urlsafe(32)
            flash(f"Welcome back, {user.FullName}.", "success")
            if role == "admin":
                return redirect(url_for("admin_dashboard"))
            return redirect(next_url or url_for("customer_home"))
        except Exception:
            if connection:
                connection.rollback()
            app.logger.exception("Login failed")
            flash("Unable to sign in. Please check the database connection and try again.", "error")
            return redirect(url_for("login", next=next_url) if next_url else url_for("login"))
        finally:
            close_db(cursor, connection)
    return render_template("login.html", next_url=next_url or "")


@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.args.get("restart") == "1":
        for key in ("password_reset_user", "password_reset_hash", "password_reset_expires", "password_reset_attempts", "password_reset_stage"):
            session.pop(key, None)
    stage = session.get("password_reset_stage", "request")
    if request.method == "POST":
        action = request.form.get("action", "request")
        if action == "request":
            email = request.form.get("email", "").strip().lower()
            if not valid_email(email):
                flash("Enter a valid email address.", "error")
                return redirect(url_for("forgot_password"))
            connection = cursor = None
            try:
                connection = get_connection(); cursor = connection.cursor()
                cursor.execute("SELECT UserID, Email FROM dbo.[User] WHERE LOWER(Email)=? AND IsActive=1", (email,))
                user = cursor.fetchone()
                # Always show the same public response to avoid revealing registered emails.
                if user:
                    code = f"{secrets.randbelow(1000000):06d}"
                    send_password_reset_code(user.Email, code)
                    session["password_reset_user"] = int(user.UserID)
                    session["password_reset_hash"] = hashlib.sha256(code.encode()).hexdigest()
                    session["password_reset_expires"] = int(time.time()) + 600
                    session["password_reset_attempts"] = 0
                    session["password_reset_stage"] = "verify"
                flash("If this email belongs to an active account, a verification code has been sent.", "success")
                return redirect(url_for("forgot_password"))
            except Exception:
                app.logger.exception("Password reset email could not be sent")
                flash("We could not send the verification email. Please try again later or contact support.", "error")
                return redirect(url_for("forgot_password"))
            finally:
                close_db(cursor, connection)
        elif action == "verify":
            code = request.form.get("code", "").strip()
            expected = session.get("password_reset_hash", "")
            if (not expected or int(time.time()) > int(session.get("password_reset_expires", 0))
                    or int(session.get("password_reset_attempts", 0)) >= 5
                    or not secrets.compare_digest(hashlib.sha256(code.encode()).hexdigest(), expected)):
                session["password_reset_attempts"] = int(session.get("password_reset_attempts", 0)) + 1
                flash("The code is invalid or expired. Request a new code if needed.", "error")
                return redirect(url_for("forgot_password"))
            session["password_reset_stage"] = "change"
            flash("Email verified. Choose a new password.", "success")
            return redirect(url_for("forgot_password"))
        elif action == "change":
            password = request.form.get("password", "")
            confirm = request.form.get("confirm_password", "")
            user_id = session.get("password_reset_user")
            if not user_id or session.get("password_reset_stage") != "change" or int(time.time()) > int(session.get("password_reset_expires", 0)):
                session.pop("password_reset_stage", None)
                flash("Your reset session expired. Please request a new code.", "error")
                return redirect(url_for("forgot_password"))
            if len(password) < 8 or password != confirm:
                flash("Passwords must match and contain at least 8 characters.", "error")
                return redirect(url_for("forgot_password"))
            connection = cursor = None
            try:
                connection = get_connection(); cursor = connection.cursor()
                cursor.execute("UPDATE dbo.[User] SET PasswordHash=? WHERE UserID=? AND IsActive=1", (generate_password_hash(password), user_id))
                connection.commit()
                for key in ("password_reset_user", "password_reset_hash", "password_reset_expires", "password_reset_attempts", "password_reset_stage"):
                    session.pop(key, None)
                flash("Your password has been reset. You can now sign in.", "success")
                return redirect(url_for("login"))
            except Exception:
                if connection: connection.rollback()
                app.logger.exception("Password reset failed")
                flash("Could not update your password. Please try again.", "error")
                return redirect(url_for("forgot_password"))
            finally:
                close_db(cursor, connection)
    return render_template("forgot_password.html", stage=stage)


@app.route("/track-order", methods=["GET", "POST"])
def track_order():
    order = None
    if request.method == "POST":
        order_number = request.form.get("order_number", "").strip()
        email = request.form.get("email", "").strip().lower()
        connection = cursor = None
        try:
            connection = get_connection(); cursor = connection.cursor()
            cursor.execute("""SELECT TOP 1 o.OrderID,o.OrderNumber,o.OrderStatus,o.CreatedAt,o.TotalAmount,
                s.ShipmentStatus,s.TrackingNumber,s.EstimatedDeliveryDate
                FROM dbo.Orders o JOIN dbo.[User] u ON u.UserID=o.UserID
                LEFT JOIN dbo.Shipment s ON s.OrderID=o.OrderID
                WHERE o.OrderNumber=? AND LOWER(u.Email)=?""", (order_number, email))
            r = cursor.fetchone()
            if r:
                order = {"OrderNumber":r.OrderNumber,"OrderStatus":r.OrderStatus,"CreatedAt":r.CreatedAt,
                         "TotalAmount":float(r.TotalAmount),"ShipmentStatus":r.ShipmentStatus,
                         "TrackingNumber":r.TrackingNumber,"EstimatedDeliveryDate":r.EstimatedDeliveryDate}
            else:
                flash("We couldn't find an order matching those details.", "error")
        except Exception:
            app.logger.exception("Track order lookup failed")
            flash("Unable to look up the order right now.", "error")
        finally:
            close_db(cursor, connection)
    return render_template("track_order.html", order=order)


@app.route("/register", methods=["GET", "POST"])
def register():
    next_url = safe_local_next(request.values.get("next"))
    if request.method == "POST":
        name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if not name or len(name) > 150 or not valid_email(email) or len(phone) > 30:
            flash("Please enter a valid name, email and phone number.", "error")
            return render_template("register.html", next_url=next_url or "")
        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return render_template("register.html", next_url=next_url or "")
        if password != confirm:
            flash("Passwords do not match.", "error")
            return render_template("register.html", next_url=next_url or "")
        connection = cursor = None
        try:
            from werkzeug.security import generate_password_hash
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                INSERT INTO dbo.[User] (FullName, Email, PasswordHash, Phone, Role, IsActive, CreatedAt)
                VALUES (?, ?, ?, ?, 'Customer', 1, SYSDATETIME())
            """, (name, email, generate_password_hash(password), phone or None))
            connection.commit()
            flash("Your customer account has been created. You can now sign in.", "success")
            return redirect(url_for("login", next=next_url) if next_url else url_for("login"))
        except Exception as exc:
            if connection:
                connection.rollback()
            app.logger.exception("Customer registration failed")
            if "duplicate" in str(exc).lower() or "unique" in str(exc).lower():
                flash("An account with this email already exists.", "error")
            else:
                flash("Could not create your account. Please try again.", "error")
        finally:
            close_db(cursor, connection)
    return render_template("register.html", next_url=next_url or "")


@app.route("/admin/promo-codes", methods=["POST"])
@admin_required
def admin_create_promo_code():
    code=request.form.get("code","").strip().upper()
    try:
        discount=float(request.form.get("discount_value","0"))
        minimum=float(request.form.get("minimum_order","0") or 0)
        per_customer=int(request.form.get("per_customer_limit","1") or 1)
        total_limit=request.form.get("total_usage_limit","").strip()
        total_limit=int(total_limit) if total_limit else None
        end_date=request.form.get("end_date","").strip()
        if not code or len(code)>50 or not (0 < discount <= 100) or minimum<0 or per_customer<1 or (total_limit is not None and total_limit<1) or not end_date:
            raise ValueError("Enter a valid code, percentage, limits and expiry date.")
        connection=get_connection(); cursor=connection.cursor()
        cursor.execute("""INSERT INTO dbo.PromoCode(Code,DiscountType,DiscountValue,MinimumOrderAmount,MaximumDiscount,TotalUsageLimit,PerCustomerLimit,StartDate,EndDate,IsActive)
            VALUES(?,'Percentage',?,?,NULL,?,?,SYSDATETIME(),DATEADD(SECOND,-1,DATEADD(DAY,1,CONVERT(datetime2,?))),1)""",(code,discount,minimum,total_limit,per_customer,end_date))
        connection.commit(); flash(f"Promo code {code} created successfully.","success")
    except ValueError as exc:
        flash(str(exc),"error")
    except Exception:
        if 'connection' in locals(): connection.rollback()
        app.logger.exception("Promo code creation failed"); flash("Could not create promo code. Check that the code is unique and the expiry date is valid.","error")
    finally:
        if 'cursor' in locals(): close_db(cursor,connection)
    return redirect(url_for("admin_dashboard")+"#promo-codes")


@app.route("/admin/promo-codes/<int:promo_id>/toggle", methods=["POST"])
@admin_required
def admin_toggle_promo_code(promo_id):
    connection=cursor=None
    try:
        connection=get_connection(); cursor=connection.cursor()
        cursor.execute("UPDATE dbo.PromoCode SET IsActive=CASE WHEN IsActive=1 THEN 0 ELSE 1 END WHERE PromoCodeID=?",(promo_id,))
        connection.commit(); flash("Promo code status updated.","success")
    except Exception:
        if connection: connection.rollback()
        app.logger.exception("Promo code update failed"); flash("Could not update promo code.","error")
    finally: close_db(cursor,connection)
    return redirect(url_for("admin_dashboard")+"#promo-codes")


@app.route("/admin/catalog")
@admin_required
def admin_catalog():
    connection=cursor=None; variants=[]
    term=request.args.get("q","").strip(); stock=request.args.get("stock","all")
    try:
        connection=get_connection(); cursor=connection.cursor()
        sql="""SELECT v.VariantID,p.ProductName,p.Description,b.BrandName,c.CategoryName,v.SKU,v.Color,v.RAM,v.Storage,v.Size,v.Price,v.StockQuantity
            FROM dbo.ProductVariant v JOIN dbo.Product p ON p.ProductID=v.ProductID
            LEFT JOIN dbo.Brand b ON b.BrandID=p.BrandID LEFT JOIN dbo.Category c ON c.CategoryID=p.CategoryID
            WHERE p.IsActive=1 AND v.IsActive=1 AND (?='' OR p.ProductName LIKE ? OR p.Description LIKE ? OR b.BrandName LIKE ? OR c.CategoryName LIKE ? OR v.SKU LIKE ?)
            AND (?='all' OR (?='out' AND v.StockQuantity=0) OR (?='low' AND v.StockQuantity BETWEEN 1 AND 3) OR (?='in' AND v.StockQuantity>3))
            ORDER BY p.ProductName,v.VariantID"""
        pattern=f"%{term}%"
        cursor.execute(sql,(term,pattern,pattern,pattern,pattern,pattern,stock,stock,stock,stock))
        variants=[{"VariantID":int(x.VariantID),"ProductName":x.ProductName,"Description":x.Description or "","Brand":x.BrandName or "","Category":x.CategoryName or "","SKU":x.SKU or "","Option":" / ".join(str(v) for v in (x.Color,x.RAM,x.Storage,x.Size) if v),"Price":float(x.Price),"Stock":int(x.StockQuantity or 0)} for x in cursor.fetchall()]
    except Exception:
        app.logger.exception("Admin catalog search failed"); flash("Could not search the catalog.","error")
    finally: close_db(cursor,connection)
    return render_template("admin_catalog.html",variants=variants,term=term,stock=stock)


@app.route("/admin/products/new", methods=["GET", "POST"])
@admin_required
def admin_add_product():
    connection = cursor = None
    if request.method == "POST":
        name = request.form.get("product_name", "").strip()
        brand_name = request.form.get("brand", "").strip()
        category_name = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        sku = request.form.get("sku", "").strip() or f"TW-{secrets.token_hex(5).upper()}"
        color = request.form.get("color", "").strip() or None
        storage = request.form.get("storage", "").strip() or None
        ram = request.form.get("ram", "").strip() or None
        size = request.form.get("size", "").strip() or None
        image_url = request.form.get("image_url", "").strip()
        try:
            price = float(request.form.get("price", "0"))
            stock = int(request.form.get("stock", "0"))
            if not name or not brand_name or not category_name or price <= 0 or stock < 0:
                raise ValueError("Please enter product, brand, category, a positive price and non-negative stock.")
            if image_url and not image_url.lower().startswith(("https://", "http://")):
                raise ValueError("Image URL must start with http:// or https://")
            connection = get_connection(); cursor = connection.cursor()
            cursor.execute("SELECT CategoryID FROM dbo.Category WHERE CategoryName=?", (category_name,))
            row = cursor.fetchone()
            if row: category_id = int(row.CategoryID)
            else:
                cursor.execute("INSERT INTO dbo.Category (CategoryName,IsActive) OUTPUT INSERTED.CategoryID VALUES (?,1)", (category_name,))
                category_id = int(cursor.fetchone().CategoryID)
            cursor.execute("SELECT BrandID FROM dbo.Brand WHERE BrandName=?", (brand_name,))
            row = cursor.fetchone()
            if row: brand_id = int(row.BrandID)
            else:
                cursor.execute("INSERT INTO dbo.Brand (BrandName,IsActive) OUTPUT INSERTED.BrandID VALUES (?,1)", (brand_name,))
                brand_id = int(cursor.fetchone().BrandID)
            cursor.execute("""INSERT INTO dbo.Product (CategoryID,BrandID,ProductName,[Description],IsActive,CreatedAt,UpdatedAt)
                OUTPUT INSERTED.ProductID VALUES (?,?,?, ?,1,SYSDATETIME(),SYSDATETIME())""",
                (category_id,brand_id,name,description or None))
            product_id = int(cursor.fetchone().ProductID)
            cursor.execute("""INSERT INTO dbo.ProductVariant (ProductID,SKU,Color,Storage,RAM,Size,Price,StockQuantity,IsActive,CreatedAt,UpdatedAt)
                OUTPUT INSERTED.VariantID VALUES (?,?,?,?,?,?,?, ?,1,SYSDATETIME(),SYSDATETIME())""",
                (product_id,sku,color,storage,ram,size,price,stock))
            variant_id = int(cursor.fetchone().VariantID)
            if image_url:
                cursor.execute("INSERT INTO dbo.ProductImage (ProductID,VariantID,ImageURL,AltText,IsPrimary,DisplayOrder) VALUES (?,?,?,?,1,0)",
                               (product_id,variant_id,image_url,name))
            if stock > 0:
                cursor.execute("""INSERT INTO dbo.InventoryTransaction
                    (VariantID,AdminUserID,TransactionType,QuantityChange,PreviousQuantity,NewQuantity,Notes)
                    VALUES (?,?,'StockIn',?,0,?,?)""",
                    (variant_id,session.get('user_id'),stock,stock,'Initial stock when product was created'))
            connection.commit()
            flash(f"Product '{name}' was added successfully.", "success")
            return redirect(url_for("admin_catalog"))
        except ValueError as exc:
            if connection: connection.rollback()
            flash(str(exc), "error")
        except Exception:
            if connection: connection.rollback()
            app.logger.exception("Admin add product failed")
            flash("Could not add this product. Check that the SKU is unique and the database is up to date.", "error")
        finally:
            close_db(cursor, connection)
    return render_template("admin_add_product.html")


@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    connection = cursor = None
    stats = {"products": 0, "variants": 0, "low_stock": 0, "out_of_stock": 0,
             "orders": 0, "pending_orders": 0, "customers": 0, "revenue": 0.0, "total_paid": 0.0, "max_sale": 0.0}
    inventory, recent_orders, top_products, shipping_zones, promo_codes, monthly_sales = [], [], [], [], [], []
    try:
        connection = get_connection()
        cursor = connection.cursor()
        queries = [
            ("products", "SELECT COUNT(*) FROM dbo.Product WHERE IsActive=1"),
            ("variants", "SELECT COUNT(*) FROM dbo.ProductVariant WHERE IsActive=1"),
            ("low_stock", "SELECT COUNT(*) FROM dbo.ProductVariant WHERE IsActive=1 AND StockQuantity BETWEEN 1 AND 3"),
            ("out_of_stock", "SELECT COUNT(*) FROM dbo.ProductVariant WHERE IsActive=1 AND StockQuantity=0"),
            ("orders", "SELECT COUNT(*) FROM dbo.Orders"),
            ("pending_orders", "SELECT COUNT(*) FROM dbo.Orders WHERE OrderStatus IN ('Pending','Confirmed','Processing')"),
            ("customers", "SELECT COUNT(*) FROM dbo.[User] WHERE [Role]='Customer' AND IsActive=1"),
            ("revenue", "SELECT COALESCE(SUM(TotalAmount),0) FROM dbo.Orders WHERE OrderStatus NOT IN ('Cancelled','Returned')"),
            ("total_paid", "SELECT COALESCE(SUM(Amount),0) FROM dbo.Payment WHERE PaymentStatus='Successful'"),
            ("max_sale", "SELECT COALESCE(MAX(TotalAmount),0) FROM dbo.Orders WHERE OrderStatus NOT IN ('Cancelled','Returned')")
        ]
        for key, sql in queries:
            cursor.execute(sql)
            value = cursor.fetchone()[0]
            stats[key] = float(value or 0) if key in ("revenue", "total_paid", "max_sale") else int(value or 0)
        cursor.execute("""
            SELECT TOP 8 v.VariantID, p.ProductName, v.Color, v.RAM, v.Storage, v.Size,
                   v.StockQuantity, v.SKU
            FROM dbo.ProductVariant v JOIN dbo.Product p ON p.ProductID=v.ProductID
            WHERE v.IsActive=1 AND p.IsActive=1 AND v.StockQuantity<=3
            ORDER BY v.StockQuantity, p.ProductName, v.VariantID
        """)
        inventory = [{"VariantID":int(r.VariantID),"ProductName":r.ProductName,"Color":r.Color,
                      "RAM":r.RAM,"Storage":r.Storage,"Size":r.Size,"StockQuantity":int(r.StockQuantity or 0),"SKU":r.SKU}
                     for r in cursor.fetchall()]
        cursor.execute("""
            SELECT TOP 100 o.OrderID,o.OrderNumber,o.OrderStatus,o.TotalAmount,o.CreatedAt,u.FullName
            FROM dbo.Orders o JOIN dbo.[User] u ON u.UserID=o.UserID
            ORDER BY o.CreatedAt DESC,o.OrderID DESC
        """)
        recent_orders = [{"OrderID":int(r.OrderID),"OrderNumber":r.OrderNumber,"OrderStatus":r.OrderStatus,
                          "TotalAmount":float(r.TotalAmount),"CreatedAt":r.CreatedAt,"FullName":r.FullName} for r in cursor.fetchall()]
        cursor.execute("""
            SELECT TOP 8 oi.ProductNameSnapshot,SUM(oi.Quantity) AS UnitsSold,
                   SUM(oi.LineTotal) AS SalesValue
            FROM dbo.OrderItem oi JOIN dbo.Orders o ON o.OrderID=oi.OrderID
            WHERE o.OrderStatus NOT IN ('Cancelled','Returned')
            GROUP BY oi.ProductNameSnapshot ORDER BY SUM(oi.Quantity) DESC,SUM(oi.LineTotal) DESC
        """)
        top_products = [{"ProductName":r.ProductNameSnapshot,"UnitsSold":int(r.UnitsSold),"SalesValue":float(r.SalesValue)} for r in cursor.fetchall()]
        cursor.execute("""
            SELECT TOP 6 FORMAT(o.CreatedAt,'yyyy-MM') AS SalesMonth,
                   SUM(CASE WHEN o.OrderStatus NOT IN ('Cancelled','Returned') THEN o.TotalAmount ELSE 0 END) AS SalesAmount,
                   COUNT(CASE WHEN o.OrderStatus NOT IN ('Cancelled','Returned') THEN 1 END) AS OrdersCount
            FROM dbo.Orders o
            WHERE o.CreatedAt >= DATEADD(MONTH,-5,DATEFROMPARTS(YEAR(GETDATE()),MONTH(GETDATE()),1))
            GROUP BY FORMAT(o.CreatedAt,'yyyy-MM') ORDER BY SalesMonth
        """)
        monthly_sales = [{"Month":r.SalesMonth,"Sales":float(r.SalesAmount or 0),"Orders":int(r.OrdersCount or 0)} for r in cursor.fetchall()]
        cursor.execute("SELECT ShippingZoneID,Governorate,City,ShippingFee,IsActive FROM dbo.ShippingZone ORDER BY Governorate,City")
        shipping_zones = [{"ShippingZoneID":int(r.ShippingZoneID),"Governorate":r.Governorate,"City":r.City,
                           "ShippingFee":float(r.ShippingFee),"IsActive":bool(r.IsActive)} for r in cursor.fetchall()]
        cursor.execute("""SELECT PromoCodeID,Code,DiscountType,DiscountValue,MinimumOrderAmount,TotalUsageLimit,PerCustomerLimit,EndDate,IsActive
            FROM dbo.PromoCode ORDER BY IsActive DESC,EndDate DESC,Code""")
        promo_codes=[{"PromoCodeID":int(r.PromoCodeID),"Code":r.Code,"DiscountType":r.DiscountType,"DiscountValue":float(r.DiscountValue),
            "MinimumOrderAmount":float(r.MinimumOrderAmount),"TotalUsageLimit":r.TotalUsageLimit,"PerCustomerLimit":int(r.PerCustomerLimit),
            "EndDate":r.EndDate,"IsActive":bool(r.IsActive)} for r in cursor.fetchall()]
    except Exception:
        app.logger.exception("Admin dashboard query failed")
        flash("Some dashboard information could not be loaded. Run the latest database migration if needed.", "error")
    finally:
        close_db(cursor, connection)
    return render_template("admin_dashboard.html", stats=stats, inventory=inventory,
                           recent_orders=recent_orders, top_products=top_products, shipping_zones=shipping_zones, promo_codes=promo_codes,
                           monthly_sales=monthly_sales)


@app.route("/admin/shipping-zones/save", methods=["POST"])
@admin_required
def admin_save_shipping_zone():
    governorate=request.form.get("governorate", "").strip()
    city=request.form.get("city", "").strip()
    fee=request.form.get("shipping_fee", type=float)
    active=1 if request.form.get("is_active") == "1" else 0
    if not governorate or not city or len(governorate)>100 or len(city)>100 or fee is None or fee<0 or fee>100000:
        flash("Enter a valid governorate, city and non-negative shipping fee.","error")
        return redirect(url_for("admin_dashboard"))
    connection=cursor=None
    try:
        connection=get_connection(); cursor=connection.cursor()
        cursor.execute("""
            IF EXISTS (SELECT 1 FROM dbo.ShippingZone WHERE Governorate=? AND City=?)
                UPDATE dbo.ShippingZone SET ShippingFee=?,IsActive=? WHERE Governorate=? AND City=?
            ELSE
                INSERT INTO dbo.ShippingZone (Governorate,City,ShippingFee,IsActive) VALUES (?,?,?,?)
        """,(governorate,city,fee,active,governorate,city,governorate,city,fee,active))
        connection.commit(); flash("Shipping zone saved.","success")
    except Exception:
        if connection: connection.rollback()
        app.logger.exception("Shipping zone save failed"); flash("Could not save this shipping zone.","error")
    finally: close_db(cursor,connection)
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/orders/<int:order_id>/update", methods=["POST"])
@admin_required
def admin_update_order(order_id):
    allowed = {"Pending", "Confirmed", "Processing", "Shipped", "Delivered", "Cancelled", "Return Requested", "Returned"}
    status = request.form.get("order_status", "").strip()
    shipment_status = request.form.get("shipment_status", "").strip()
    tracking_number = request.form.get("tracking_number", "").strip()[:80]
    eta = request.form.get("estimated_delivery", "").strip()
    location = request.form.get("tracking_location", "").strip()[:150]
    note = request.form.get("tracking_note", "").strip()[:500]
    payment_status = request.form.get("payment_status", "").strip()
    if payment_status and payment_status not in {"Pending", "Successful", "Failed", "Refunded"}:
        flash("Choose a valid payment status.", "error")
        return redirect(url_for("admin_dashboard"))
    shipment_allowed = {"Preparing", "Shipped", "In Transit", "Out for Delivery", "Delivered", "Failed", "Returned", "Cancelled"}
    if status == "Cancelled" and not shipment_status:
        shipment_status = "Cancelled"
    if status not in allowed or (shipment_status and shipment_status not in shipment_allowed):
        flash("Choose a valid order and shipment status.", "error")
        return redirect(url_for("admin_dashboard"))
    connection = cursor = None
    try:
        connection = get_connection(); cursor = connection.cursor()
        cursor.execute("SELECT OrderStatus FROM dbo.Orders WITH (UPDLOCK,HOLDLOCK) WHERE OrderID=?", (order_id,))
        previous_order = cursor.fetchone()
        if not previous_order:
            connection.rollback(); flash("Order not found.", "error"); return redirect(url_for("admin_dashboard"))
        previous_status = previous_order.OrderStatus
        if status == "Cancelled" and previous_status not in ("Pending", "Confirmed", "Processing", "Cancelled"):
            connection.rollback()
            flash("Orders that have already shipped or been delivered must use the return workflow, not cancellation.", "error")
            return redirect(url_for("admin_dashboard"))
        # Restore stock once if an order is cancelled before dispatch. The inventory ledger prevents double-restocking.
        if status == "Cancelled" and previous_status != "Cancelled":
            cursor.execute("SELECT OrderItemID,VariantID,Quantity FROM dbo.OrderItem WHERE OrderID=? AND VariantID IS NOT NULL", (order_id,))
            for sold_item in cursor.fetchall():
                cursor.execute("SELECT 1 FROM dbo.InventoryTransaction WHERE OrderItemID=? AND TransactionType='Cancellation'", (sold_item.OrderItemID,))
                if cursor.fetchone():
                    continue
                cursor.execute("SELECT StockQuantity FROM dbo.ProductVariant WITH (UPDLOCK,HOLDLOCK) WHERE VariantID=?", (sold_item.VariantID,))
                stock_row = cursor.fetchone()
                if stock_row:
                    old_qty = int(stock_row.StockQuantity or 0)
                    restored_qty = old_qty + int(sold_item.Quantity)
                    cursor.execute("UPDATE dbo.ProductVariant SET StockQuantity=?,UpdatedAt=SYSDATETIME() WHERE VariantID=?", (restored_qty,sold_item.VariantID))
                    cursor.execute("""
                        INSERT INTO dbo.InventoryTransaction (VariantID,AdminUserID,OrderItemID,TransactionType,QuantityChange,PreviousQuantity,NewQuantity,Notes)
                        VALUES (?,?,?,'Cancellation',?,?,?,'Stock restored after admin cancelled the order')
                    """, (sold_item.VariantID,session.get("user_id"),sold_item.OrderItemID,int(sold_item.Quantity),old_qty,restored_qty))
        cursor.execute("UPDATE dbo.Orders SET OrderStatus=?,UpdatedAt=SYSDATETIME() WHERE OrderID=?", (status, order_id))
        if payment_status:
            cursor.execute("""
                UPDATE dbo.Payment SET PaymentStatus=?,
                    PaidAt=CASE WHEN ?='Successful' THEN COALESCE(PaidAt,SYSDATETIME()) ELSE PaidAt END
                WHERE OrderID=?
            """, (payment_status,payment_status,order_id))
        cursor.execute("""
            IF EXISTS (SELECT 1 FROM dbo.Shipment WHERE OrderID=?)
                UPDATE dbo.Shipment SET ShipmentStatus=COALESCE(NULLIF(?,''),ShipmentStatus),
                    TrackingNumber=COALESCE(NULLIF(?,''),TrackingNumber),
                    ShippedAt=CASE WHEN ? IN ('Shipped','In Transit','Out for Delivery','Delivered') THEN COALESCE(ShippedAt,SYSDATETIME()) ELSE ShippedAt END,
                    DeliveredAt=CASE WHEN ?='Delivered' THEN COALESCE(DeliveredAt,SYSDATETIME()) ELSE DeliveredAt END,
                    EstimatedDeliveryDate=CASE WHEN ?='' THEN EstimatedDeliveryDate ELSE TRY_CONVERT(date,?) END
                WHERE OrderID=?
            ELSE
                INSERT INTO dbo.Shipment (OrderID,TrackingNumber,ShipmentStatus,ShippedAt,DeliveredAt,EstimatedDeliveryDate)
                VALUES (?,NULLIF(?,''),COALESCE(NULLIF(?,''),'Preparing'),
                    CASE WHEN ? IN ('Shipped','In Transit','Out for Delivery','Delivered') THEN SYSDATETIME() END,
                    CASE WHEN ?='Delivered' THEN SYSDATETIME() END,TRY_CONVERT(date,NULLIF(?,'')))
        """, (order_id,shipment_status,tracking_number,shipment_status,shipment_status,eta,eta,order_id,
              order_id,tracking_number,shipment_status,shipment_status,shipment_status,eta))
        if note or location or shipment_status:
            cursor.execute("SELECT ShipmentID,ShipmentStatus FROM dbo.Shipment WHERE OrderID=?", (order_id,))
            ship = cursor.fetchone()
            if ship:
                cursor.execute("""
                    INSERT INTO dbo.ShipmentTracking (ShipmentID,TrackingStatus,[Location],[Description],UpdatedAt)
                    VALUES (?,?,?,?,SYSDATETIME())
                """, (ship.ShipmentID, shipment_status or ship.ShipmentStatus, location or None, note or f"Order status updated to {status}"))
        connection.commit()
        flash("Order and shipment information updated.", "success")
    except Exception:
        if connection: connection.rollback()
        app.logger.exception("Admin order update failed")
        flash("Could not update this order. Check that the database migration has been applied.", "error")
    finally:
        close_db(cursor, connection)
    return redirect(url_for("admin_dashboard"))


@app.route("/notify-when-available", methods=["POST"])
def notify_when_available():
    variant_id = request.form.get("variant_id", type=int)
    email = request.form.get("email", "").strip().lower()
    if not variant_id or not valid_email(email):
        flash("Please enter a valid email address.", "error")
        return redirect(request.referrer or url_for("index"))

    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("""
            SELECT v.StockQuantity, v.IsActive AS IsVariantActive, p.IsActive AS IsProductActive
            FROM dbo.ProductVariant v INNER JOIN dbo.Product p ON p.ProductID=v.ProductID
            WHERE v.VariantID=?
        """, (variant_id,))
        row = cursor.fetchone()
        if not row or not row.IsVariantActive or not row.IsProductActive:
            flash("This product option is no longer available.", "error")
            return redirect(request.referrer or url_for("index"))
        if int(row.StockQuantity or 0) > 0:
            flash("This option is already available. You can add it to your cart.", "success")
            return redirect(request.referrer or url_for("index"))

        user_id = session.get("user_id")
        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1 FROM dbo.RestockNotification
                WHERE VariantID=? AND Email=? AND NotificationStatus='Pending'
            )
            INSERT INTO dbo.RestockNotification (VariantID, UserID, Email, NotificationStatus)
            VALUES (?, ?, ?, 'Pending');
        """, (variant_id, email, variant_id, user_id, email))
        connection.commit()
        flash("You're subscribed. We'll email you when this option is back in stock.", "success")
    except Exception:
        if connection:
            connection.rollback()
        app.logger.exception("Restock subscription failed")
        flash("Could not save your notification request. Please try again.", "error")
    finally:
        close_db(cursor, connection)
    return redirect(request.referrer or url_for("index"))


@app.route("/admin/restock", methods=["POST"])
@admin_required
def admin_restock_variant():
    variant_id = request.form.get("variant_id", type=int)
    quantity_to_add = request.form.get("quantity_to_add", type=int)
    if not variant_id or not quantity_to_add or quantity_to_add < 1 or quantity_to_add > 100000:
        flash("Enter a valid restock quantity.", "error")
        return redirect(url_for("admin_dashboard"))

    connection = cursor = None
    sent_count = 0
    pending_count = 0
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("""
            SELECT v.StockQuantity, p.ProductName, v.Color, v.RAM, v.Storage, v.Size
            FROM dbo.ProductVariant v INNER JOIN dbo.Product p ON p.ProductID=v.ProductID
            WHERE v.VariantID=? AND v.IsActive=1 AND p.IsActive=1
        """, (variant_id,))
        variant = cursor.fetchone()
        if not variant:
            flash("Variant not found.", "error")
            return redirect(url_for("admin_dashboard"))
        previous_stock = int(variant.StockQuantity or 0)
        new_stock = previous_stock + quantity_to_add
        cursor.execute("UPDATE dbo.ProductVariant SET StockQuantity=?, UpdatedAt=SYSDATETIME() WHERE VariantID=?",
                       (new_stock, variant_id))
        cursor.execute("""
            INSERT INTO dbo.InventoryTransaction
                (VariantID, AdminUserID, TransactionType, QuantityChange, PreviousQuantity, NewQuantity, Notes)
            VALUES (?, ?, 'StockIn', ?, ?, ?, 'Admin restock from dashboard')
        """, (variant_id, session.get("user_id"), quantity_to_add, previous_stock, new_stock))
        cursor.execute("""
            SELECT NotificationID, Email FROM dbo.RestockNotification
            WHERE VariantID=? AND NotificationStatus='Pending'
            ORDER BY CreatedAt, NotificationID
        """, (variant_id,))
        subscribers = cursor.fetchall()
        pending_count = len(subscribers)
        connection.commit()

        # Send only after the stock transaction commits. Failed messages remain Pending.
        if new_stock > 0 and subscribers:
            label = " / ".join(str(x) for x in (variant.Color, variant.RAM, variant.Storage, variant.Size) if x)
            for subscriber in subscribers:
                try:
                    send_restock_email(subscriber.Email, variant.ProductName, label or "Standard option", new_stock)
                    cursor.execute("""
                        UPDATE dbo.RestockNotification
                        SET NotificationStatus='Sent', SentAt=SYSDATETIME()
                        WHERE NotificationID=? AND NotificationStatus='Pending'
                    """, (subscriber.NotificationID,))
                    connection.commit()
                    sent_count += 1
                except Exception:
                    connection.rollback()
                    app.logger.exception("Could not send restock email for notification %s", subscriber.NotificationID)
            if sent_count:
                flash(f"Stock updated. Restock emails sent: {sent_count}.", "success")
            if sent_count < pending_count:
                flash(f"Stock updated, but {pending_count - sent_count} email(s) remain pending. Check SMTP settings in .env and retry after fixing them.", "error")
        else:
            flash(f"Stock updated successfully. New quantity: {new_stock}.", "success")
    except Exception:
        if connection:
            connection.rollback()
        app.logger.exception("Admin restock failed")
        flash("Could not update stock. No partial stock update was committed.", "error")
    finally:
        close_db(cursor, connection)
    if request.form.get("return_to") == "catalog":
        return redirect(url_for("admin_catalog", q=request.form.get("q", ""), stock=request.form.get("stock", "all")))
    return redirect(url_for("admin_dashboard"))


def validate_promo_code(cursor, code, user_id, subtotal):
    code=(code or "").strip().upper()
    if not code: return None, 0.0, ""
    cursor.execute("""SELECT PromoCodeID,DiscountType,DiscountValue,MinimumOrderAmount,MaximumDiscount,TotalUsageLimit,PerCustomerLimit
        FROM dbo.PromoCode WHERE UPPER(Code)=? AND IsActive=1 AND StartDate<=SYSDATETIME() AND EndDate>=SYSDATETIME()""",(code,))
    promo=cursor.fetchone()
    if not promo: return None,0.0,"This promo code is invalid, inactive or expired."
    if code == "NEW10":
        cursor.execute("SELECT COUNT(*) FROM dbo.Orders WHERE UserID=? AND OrderStatus NOT IN ('Cancelled','Returned')", (user_id,))
        if int(cursor.fetchone()[0] or 0) > 0:
            return None,0.0,"NEW10 is available for your first successful order only."
    if subtotal < float(promo.MinimumOrderAmount or 0): return None,0.0,f"This code requires a minimum order of {float(promo.MinimumOrderAmount):,.2f} EGP."
    cursor.execute("SELECT COUNT(*) FROM dbo.PromoCodeUsage WHERE PromoCodeID=?",(promo.PromoCodeID,)); total_used=int(cursor.fetchone()[0] or 0)
    if promo.TotalUsageLimit is not None and total_used>=int(promo.TotalUsageLimit): return None,0.0,"This promo code has reached its usage limit."
    cursor.execute("SELECT COUNT(*) FROM dbo.PromoCodeUsage WHERE PromoCodeID=? AND UserID=?",(promo.PromoCodeID,user_id)); user_used=int(cursor.fetchone()[0] or 0)
    if user_used>=int(promo.PerCustomerLimit): return None,0.0,"You have already used this promo code the maximum number of times."
    discount=subtotal*float(promo.DiscountValue)/100 if promo.DiscountType=="Percentage" else float(promo.DiscountValue)
    if promo.MaximumDiscount is not None: discount=min(discount,float(promo.MaximumDiscount))
    return promo,float(min(subtotal,discount)),"Promo code applied successfully."


@app.route("/checkout", methods=["GET", "POST"])
@customer_required
def checkout():
    connection = cursor = None
    try:
        connection = get_connection(); cursor = connection.cursor()
        cart_id = current_cart_id(cursor, create=False)
        if not cart_id:
            flash("Your cart is empty.", "error")
            return redirect(url_for("cart"))
        cursor.execute("""
            SELECT ci.VariantID,ci.Quantity,v.Price,v.StockQuantity,v.Color,v.RAM,v.Storage,v.Size,
                   p.ProductName,v.SKU
            FROM dbo.CartItem ci JOIN dbo.ProductVariant v ON v.VariantID=ci.VariantID
            JOIN dbo.Product p ON p.ProductID=v.ProductID
            WHERE ci.CartID=? AND v.IsActive=1 AND p.IsActive=1
        """, (cart_id,))
        items = cursor.fetchall()
        if not items:
            flash("Your cart is empty.", "error"); return redirect(url_for("cart"))
        subtotal = sum(float(r.Price) * int(r.Quantity) for r in items)
        promo_code=session.get("checkout_promo_code", "")
        promo, discount_amount, promo_message=validate_promo_code(cursor,promo_code,session["user_id"],subtotal) if promo_code else (None,0.0,"")
        cursor.execute("SELECT TOP 1 FullName,Phone FROM dbo.[User] WHERE UserID=?", (session["user_id"],))
        user = cursor.fetchone()
        cursor.execute("SELECT TOP 1 Governorate,City,Street,Building,Apartment,PostalCode,AdditionalInfo FROM dbo.CustomerAddress WHERE UserID=?", (session["user_id"],))
        address = cursor.fetchone()
        form_data = {"full_name":user.FullName if user else session.get("name", ""),
                     "phone":user.Phone or "" if user else "",
                     "governorate":address.Governorate if address else "",
                     "city":address.City if address else "", "street":address.Street if address else "",
                     "building":address.Building or "" if address else "", "apartment":address.Apartment or "" if address else "",
                     "postal_code":address.PostalCode or "" if address else "", "additional_info":address.AdditionalInfo or "" if address else ""}
        cursor.execute("SELECT Governorate,City,ShippingFee FROM dbo.ShippingZone WHERE IsActive=1 ORDER BY Governorate,City")
        zones = [{"Governorate":r.Governorate,"City":r.City,"ShippingFee":float(r.ShippingFee)} for r in cursor.fetchall()]
        default_shipping = 70.0
        estimated_shipping = next((z["ShippingFee"] for z in zones if z["Governorate"].casefold()==(form_data["governorate"] or "").casefold() and z["City"].casefold()==(form_data["city"] or "").casefold()), default_shipping)
        if request.method == "GET":
            return render_template("checkout.html", items=items, subtotal=subtotal, form_data=form_data, zones=zones,
                                   default_shipping=default_shipping, estimated_shipping=estimated_shipping,
                                   promo_code=promo_code, discount_amount=discount_amount, promo_message=promo_message)
        data = {k:request.form.get(k, "").strip() for k in ("full_name","phone","governorate","city","street","building","apartment","postal_code","additional_info","customer_notes")}
        if request.form.get("action")=="apply_promo":
            entered=request.form.get("promo_code","").strip().upper()
            promo, discount_amount, promo_message=validate_promo_code(cursor,entered,session["user_id"],subtotal)
            if promo:
                session["checkout_promo_code"]=entered; promo_code=entered
                flash(promo_message,"success")
            else:
                session.pop("checkout_promo_code",None); promo_code=""; discount_amount=0.0
                flash(promo_message or "Enter a promo code.","error")
            connection.rollback()
            return render_template("checkout.html",items=items,subtotal=subtotal,form_data=data,zones=zones,default_shipping=default_shipping,
                estimated_shipping=next((z["ShippingFee"] for z in zones if z["Governorate"].casefold()==data["governorate"].casefold() and z["City"].casefold()==data["city"].casefold()),default_shipping),
                promo_code=promo_code,discount_amount=discount_amount,promo_message=promo_message)
        payment_method=request.form.get("payment_method","COD").upper()
        if payment_method!="COD":
            flash("Visa payments are not enabled yet. A secure payment gateway (such as Paymob) must be configured before card payments can be accepted.","error")
            return redirect(url_for("checkout"))
        estimated_shipping = next((z["ShippingFee"] for z in zones if z["Governorate"].casefold()==data["governorate"].casefold() and z["City"].casefold()==data["city"].casefold()), default_shipping)
        if not all(data[k] for k in ("full_name","phone","governorate","city","street")):
            flash("Please complete your name, phone, governorate, city and street.", "error")
            return render_template("checkout.html", items=items, subtotal=subtotal, form_data=data, zones=zones,
                                   default_shipping=default_shipping, estimated_shipping=estimated_shipping,
                                   promo_code=promo_code, discount_amount=discount_amount, promo_message=promo_message)
        if len(data["full_name"])>150 or len(data["phone"])>30 or len(data["governorate"])>100 or len(data["city"])>100 or len(data["street"])>200:
            flash("One or more shipping fields are too long.", "error")
            return render_template("checkout.html", items=items, subtotal=subtotal, form_data=data, zones=zones,
                                   default_shipping=default_shipping, estimated_shipping=estimated_shipping,
                                   promo_code=promo_code, discount_amount=discount_amount, promo_message=promo_message)
        cursor.execute("SELECT TOP 1 ShippingZoneID,ShippingFee FROM dbo.ShippingZone WHERE IsActive=1 AND Governorate=? AND City=?", (data["governorate"],data["city"]))
        zone=cursor.fetchone()
        shipping_zone_id=int(zone.ShippingZoneID) if zone else None
        shipping_fee=float(zone.ShippingFee) if zone else 70.0
        if shipping_fee < 0: shipping_fee=70.0
        # Re-read and lock cart stock inside the checkout transaction.
        cursor.execute("""
            SELECT ci.VariantID,ci.Quantity,v.Price,v.StockQuantity,v.Color,v.RAM,v.Storage,v.Size,p.ProductName,v.SKU
            FROM dbo.CartItem ci WITH (UPDLOCK,HOLDLOCK)
            JOIN dbo.ProductVariant v WITH (UPDLOCK,HOLDLOCK) ON v.VariantID=ci.VariantID
            JOIN dbo.Product p ON p.ProductID=v.ProductID
            WHERE ci.CartID=? AND v.IsActive=1 AND p.IsActive=1
        """, (cart_id,))
        locked_items=cursor.fetchall()
        if not locked_items:
            connection.rollback(); flash("Your cart is empty.","error"); return redirect(url_for("cart"))
        for item in locked_items:
            if int(item.Quantity)>int(item.StockQuantity or 0):
                connection.rollback(); flash(f"Not enough stock for {item.ProductName}. Please update your cart.","error"); return redirect(url_for("cart"))
        subtotal=sum(float(r.Price)*int(r.Quantity) for r in locked_items)
        promo_code=session.get("checkout_promo_code", "")
        promo, discount_amount, promo_message=validate_promo_code(cursor,promo_code,session["user_id"],subtotal) if promo_code else (None,0.0,"")
        if promo_code and not promo:
            connection.rollback(); session.pop("checkout_promo_code",None); flash(promo_message,"error"); return redirect(url_for("checkout"))
        total=max(0.0,subtotal-discount_amount)+shipping_fee
        import uuid
        order_number="TW-"+uuid.uuid4().hex[:10].upper()
        cursor.execute("""
            INSERT INTO dbo.Orders (UserID,ShippingZoneID,OrderNumber,OrderStatus,Subtotal,DiscountAmount,ShippingFee,TotalAmount,
                ShippingName,ShippingPhone,ShippingGovernorate,ShippingCity,ShippingStreet,ShippingBuilding,ShippingApartment,
                ShippingPostalCode,ShippingAdditionalInfo,CustomerNotes,CreatedAt,UpdatedAt)
            OUTPUT INSERTED.OrderID
            VALUES (?,?,?,'Pending',?,?,?,?,?,?,?,?,?,?,?,?,?,?,SYSDATETIME(),SYSDATETIME())
        """, (session["user_id"],shipping_zone_id,order_number,subtotal,discount_amount,shipping_fee,total,data["full_name"],data["phone"],
              data["governorate"],data["city"],data["street"],data["building"] or None,data["apartment"] or None,
              data["postal_code"] or None,data["additional_info"] or None,data["customer_notes"] or None))
        order_id=int(cursor.fetchone()[0])
        for item in locked_items:
            previous=int(item.StockQuantity or 0); qty=int(item.Quantity); new_stock=previous-qty
            cursor.execute("UPDATE dbo.ProductVariant SET StockQuantity=?,UpdatedAt=SYSDATETIME() WHERE VariantID=? AND StockQuantity>=?", (new_stock,item.VariantID,qty))
            if cursor.rowcount != 1:
                raise RuntimeError("Stock changed while the order was being placed. Please retry.")
            variant_label=" / ".join(str(x) for x in (item.Color,item.RAM,item.Storage,item.Size) if x) or "Standard"
            line_total=float(item.Price)*qty
            cursor.execute("""
                INSERT INTO dbo.OrderItem (OrderID,VariantID,ProductNameSnapshot,VariantSnapshot,SKUSnapshot,UnitPrice,Quantity,LineTotal)
                OUTPUT INSERTED.OrderItemID
                VALUES (?,?,?,?,?,?,?,?)
            """, (order_id,item.VariantID,item.ProductName,variant_label,item.SKU,float(item.Price),qty,line_total))
            order_item_id=int(cursor.fetchone()[0])
            cursor.execute("""
                INSERT INTO dbo.InventoryTransaction (VariantID,AdminUserID,OrderItemID,TransactionType,QuantityChange,PreviousQuantity,NewQuantity,Notes)
                VALUES (?,NULL,?,'Sale',?,?,?,'Stock deducted when customer placed order')
            """, (item.VariantID,order_item_id,-qty,previous,new_stock))
        cursor.execute("INSERT INTO dbo.Payment (OrderID,PaymentMethod,PaymentStatus,Amount,CreatedAt) VALUES (?,'COD','Pending',?,SYSDATETIME())", (order_id,total))
        if promo:
            cursor.execute("INSERT INTO dbo.PromoCodeUsage (PromoCodeID,UserID,OrderID,DiscountApplied) VALUES (?,?,?,?)",(promo.PromoCodeID,session["user_id"],order_id,discount_amount))
        cursor.execute("INSERT INTO dbo.Shipment (OrderID,ShipmentStatus) VALUES (?,'Preparing')", (order_id,))
        cursor.execute("SELECT ShipmentID FROM dbo.Shipment WHERE OrderID=?", (order_id,)); shipment_id=cursor.fetchone().ShipmentID
        cursor.execute("INSERT INTO dbo.ShipmentTracking (ShipmentID,TrackingStatus,[Location],[Description]) VALUES (?,'Preparing',?,'Your order has been received and is awaiting confirmation.')", (shipment_id,data["city"]))
        cursor.execute("""
            UPDATE dbo.[User] SET FullName=?,Phone=? WHERE UserID=?;
            IF EXISTS (SELECT 1 FROM dbo.CustomerAddress WHERE UserID=?)
                UPDATE dbo.CustomerAddress SET Governorate=?,City=?,Street=?,Building=?,Apartment=?,PostalCode=?,AdditionalInfo=?,UpdatedAt=SYSDATETIME() WHERE UserID=?
            ELSE
                INSERT INTO dbo.CustomerAddress (UserID,Governorate,City,Street,Building,Apartment,PostalCode,AdditionalInfo)
                VALUES (?,?,?,?,?,?,?,?)
        """, (data["full_name"],data["phone"],session["user_id"],session["user_id"],data["governorate"],data["city"],data["street"],data["building"] or None,
              data["apartment"] or None,data["postal_code"] or None,data["additional_info"] or None,session["user_id"],session["user_id"],data["governorate"],data["city"],data["street"],
              data["building"] or None,data["apartment"] or None,data["postal_code"] or None,data["additional_info"] or None))
        cursor.execute("DELETE FROM dbo.CartItem WHERE CartID=?", (cart_id,))
        cursor.execute("UPDATE dbo.Cart SET CartStatus='Converted',UpdatedAt=SYSDATETIME() WHERE CartID=?", (cart_id,))
        connection.commit()
        session.pop("checkout_promo_code",None)
        flash("Your order has been placed successfully. Payment method: Cash on Delivery.","success")
        return redirect(url_for("order_details",order_id=order_id))
    except Exception as exc:
        if connection: connection.rollback()
        app.logger.exception("Checkout failed")
        flash("We could not place your order. Please check your details, stock and database migration, then try again.","error")
        return redirect(url_for("checkout"))
    finally:
        close_db(cursor,connection)


@app.route("/my-orders")
@customer_required
def my_orders():
    connection=cursor=None
    orders=[]
    try:
        connection=get_connection(); cursor=connection.cursor()
        cursor.execute("""
            SELECT o.OrderID,o.OrderNumber,o.OrderStatus,o.TotalAmount,o.CreatedAt,
                   s.ShipmentStatus,s.TrackingNumber,s.EstimatedDeliveryDate
            FROM dbo.Orders o LEFT JOIN dbo.Shipment s ON s.OrderID=o.OrderID
            WHERE o.UserID=? ORDER BY o.CreatedAt DESC
        """, (session["user_id"],))
        orders=[{"OrderID":int(r.OrderID),"OrderNumber":r.OrderNumber,"OrderStatus":r.OrderStatus,
                 "TotalAmount":float(r.TotalAmount),"CreatedAt":r.CreatedAt,"ShipmentStatus":r.ShipmentStatus,
                 "TrackingNumber":r.TrackingNumber,"EstimatedDeliveryDate":r.EstimatedDeliveryDate} for r in cursor.fetchall()]
    except Exception:
        app.logger.exception("Customer order list failed"); flash("Could not load your orders.","error")
    finally: close_db(cursor,connection)
    return render_template("my_orders.html",orders=orders)


@app.route("/orders/<int:order_id>")
@customer_required
def order_details(order_id):
    connection=cursor=None; order=None; items=[]; tracking=[]
    try:
        connection=get_connection(); cursor=connection.cursor()
        cursor.execute("""
            SELECT o.*,s.ShipmentStatus,s.TrackingNumber,s.ShippedAt,s.DeliveredAt,s.EstimatedDeliveryDate,
                   p.PaymentMethod,p.PaymentStatus
            FROM dbo.Orders o LEFT JOIN dbo.Shipment s ON s.OrderID=o.OrderID
            LEFT JOIN dbo.Payment p ON p.OrderID=o.OrderID
            WHERE o.OrderID=? AND o.UserID=?
        """,(order_id,session["user_id"]))
        r=cursor.fetchone()
        if not r: return render_template("order_details.html",order=None,items=[],tracking=[]),404
        order={"OrderID":int(r.OrderID),"OrderNumber":r.OrderNumber,"OrderStatus":r.OrderStatus,"Subtotal":float(r.Subtotal),
               "DiscountAmount":float(r.DiscountAmount or 0),"ShippingFee":float(r.ShippingFee),"TotalAmount":float(r.TotalAmount),"CreatedAt":r.CreatedAt,
               "ShippingName":r.ShippingName,"ShippingPhone":r.ShippingPhone,"ShippingGovernorate":r.ShippingGovernorate,
               "ShippingCity":r.ShippingCity,"ShippingStreet":r.ShippingStreet,"ShipmentStatus":r.ShipmentStatus,
               "TrackingNumber":r.TrackingNumber,"EstimatedDeliveryDate":r.EstimatedDeliveryDate,
               "PaymentMethod":r.PaymentMethod,"PaymentStatus":r.PaymentStatus}
        cursor.execute("SELECT ProductNameSnapshot,VariantSnapshot,UnitPrice,Quantity,LineTotal FROM dbo.OrderItem WHERE OrderID=?",(order_id,))
        items=[{"ProductName":x.ProductNameSnapshot,"Variant":x.VariantSnapshot,"UnitPrice":float(x.UnitPrice),"Quantity":int(x.Quantity),"LineTotal":float(x.LineTotal)} for x in cursor.fetchall()]
        cursor.execute("SELECT t.TrackingStatus,t.Location,t.Description,t.UpdatedAt FROM dbo.ShipmentTracking t JOIN dbo.Shipment s ON s.ShipmentID=t.ShipmentID WHERE s.OrderID=? ORDER BY t.UpdatedAt DESC,t.TrackingID DESC",(order_id,))
        tracking=[{"Status":x.TrackingStatus,"Location":x.Location,"Description":x.Description,"UpdatedAt":x.UpdatedAt} for x in cursor.fetchall()]
    except Exception:
        app.logger.exception("Customer order detail failed"); flash("Could not load order details.","error")
    finally: close_db(cursor,connection)
    return render_template("order_details.html",order=order,items=items,tracking=tracking)


@app.route("/customer/home")
@customer_required
def customer_home():
    return redirect(url_for("index"))


@app.route("/account", methods=["GET", "POST"])
@app.route("/my-account", methods=["GET", "POST"])
def account_profile():
    if not session.get("user_id"):
        return redirect(url_for("login", next=request.path))
    connection = cursor = None
    profile = {}; address = {}; orders = []; cart_items = []
    try:
        connection = get_connection(); cursor = connection.cursor()
        cursor.execute("SELECT FullName,Email,Phone,CreatedAt FROM dbo.[User] WHERE UserID=?", (session["user_id"],))
        row = cursor.fetchone()
        if not row:
            flash("Account could not be found.", "error"); return redirect(url_for("logout"))
        profile = {"FullName":row.FullName,"Email":row.Email,"Phone":row.Phone or "","CreatedAt":row.CreatedAt}
        cursor.execute("SELECT Governorate,City,Street,Building,Apartment,PostalCode,AdditionalInfo FROM dbo.CustomerAddress WHERE UserID=?", (session["user_id"],))
        a = cursor.fetchone()
        if a: address = {"Governorate":a.Governorate,"City":a.City,"Street":a.Street,"Building":a.Building or "","Apartment":a.Apartment or "","PostalCode":a.PostalCode or "","AdditionalInfo":a.AdditionalInfo or ""}
        if request.method == "POST":
            name=request.form.get("full_name","").strip(); phone=request.form.get("phone","").strip()
            if not name or len(name)>150 or len(phone)>30:
                flash("Enter a valid name and phone number.","error")
            else:
                cursor.execute("UPDATE dbo.[User] SET FullName=?,Phone=? WHERE UserID=?",(name,phone or None,session["user_id"]))
                session["name"]=name
                if session.get("role")=="customer":
                    fields={k:request.form.get(k,"").strip() for k in ("governorate","city","street","building","apartment","postal_code","additional_info")}
                    if fields["governorate"] and fields["city"] and fields["street"]:
                        cursor.execute("""IF EXISTS(SELECT 1 FROM dbo.CustomerAddress WHERE UserID=?)
                            UPDATE dbo.CustomerAddress SET Governorate=?,City=?,Street=?,Building=?,Apartment=?,PostalCode=?,AdditionalInfo=?,UpdatedAt=SYSDATETIME() WHERE UserID=?
                            ELSE INSERT INTO dbo.CustomerAddress(UserID,Governorate,City,Street,Building,Apartment,PostalCode,AdditionalInfo) VALUES(?,?,?,?,?,?,?,?)""",
                            (session["user_id"],fields["governorate"],fields["city"],fields["street"],fields["building"] or None,fields["apartment"] or None,fields["postal_code"] or None,fields["additional_info"] or None,session["user_id"],session["user_id"],fields["governorate"],fields["city"],fields["street"],fields["building"] or None,fields["apartment"] or None,fields["postal_code"] or None,fields["additional_info"] or None))
                connection.commit(); flash("Your account details have been saved.","success")
                return redirect(url_for("account_profile"))
        if session.get("role")=="customer":
            cursor.execute("""SELECT TOP 20 o.OrderID,o.OrderNumber,o.OrderStatus,o.TotalAmount,o.CreatedAt,s.ShipmentStatus
                FROM dbo.Orders o LEFT JOIN dbo.Shipment s ON s.OrderID=o.OrderID WHERE o.UserID=? ORDER BY o.CreatedAt DESC""",(session["user_id"],))
            orders=[{"OrderID":int(x.OrderID),"OrderNumber":x.OrderNumber,"OrderStatus":x.OrderStatus,"TotalAmount":float(x.TotalAmount),"CreatedAt":x.CreatedAt,"ShipmentStatus":x.ShipmentStatus} for x in cursor.fetchall()]
            cart_id=current_cart_id(cursor,create=False)
            if cart_id:
                cursor.execute("""SELECT p.ProductName,ci.Quantity,v.Price FROM dbo.CartItem ci JOIN dbo.ProductVariant v ON v.VariantID=ci.VariantID JOIN dbo.Product p ON p.ProductID=v.ProductID WHERE ci.CartID=? ORDER BY ci.AddedAt DESC""",(cart_id,))
                cart_items=[{"ProductName":x.ProductName,"Quantity":int(x.Quantity),"Price":float(x.Price)} for x in cursor.fetchall()]
    except Exception:
        if connection: connection.rollback()
        app.logger.exception("Account profile failed"); flash("Could not load or save your account details.","error")
    finally: close_db(cursor,connection)
    return render_template("account.html",profile=profile,address=address,orders=orders,cart_items=cart_items,is_admin=session.get("role")=="admin")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))


@app.route("/api/products")
def get_products():
    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                p.ProductID, p.ProductName, p.Description, c.CategoryName, b.BrandName,
                MIN(v.Price) AS Price,
                SUM(CASE WHEN v.IsActive = 1 THEN v.StockQuantity ELSE 0 END) AS TotalStock,
                img.ImageURL,
                TRY_CONVERT(float, rating.SpecificationValue) AS Rating,
                TRY_CONVERT(int, review_count.SpecificationValue) AS ReviewCount,
                TRY_CONVERT(float, discount_spec.SpecificationValue) AS Discount,
                TRY_CONVERT(float, original_price_spec.SpecificationValue) AS OriginalPrice
            FROM dbo.Product p
            LEFT JOIN dbo.Category c ON c.CategoryID = p.CategoryID
            LEFT JOIN dbo.Brand b ON b.BrandID = p.BrandID
            LEFT JOIN dbo.ProductVariant v ON v.ProductID = p.ProductID AND v.IsActive = 1
            OUTER APPLY (
                SELECT TOP 1 pi.ImageURL
                FROM dbo.ProductImage pi
                LEFT JOIN dbo.ProductVariant iv ON iv.VariantID = pi.VariantID
                WHERE pi.ProductID = p.ProductID
                ORDER BY CASE WHEN pi.IsPrimary = 1 THEN 0 ELSE 1 END,
                         pi.DisplayOrder, pi.ImageID
            ) img
            OUTER APPLY (
                SELECT TOP 1 SpecificationValue
                FROM dbo.ProductSpecification
                WHERE ProductID = p.ProductID AND SpecificationName = 'Amazon Rating'
                ORDER BY SpecificationID DESC
            ) rating
            OUTER APPLY (
                SELECT TOP 1 SpecificationValue
                FROM dbo.ProductSpecification
                WHERE ProductID = p.ProductID AND SpecificationName = 'Amazon Review Count'
                ORDER BY SpecificationID DESC
            ) review_count
            OUTER APPLY (
                SELECT TOP 1 SpecificationValue
                FROM dbo.ProductSpecification
                WHERE ProductID = p.ProductID AND SpecificationName = 'Amazon Discount Percent'
                ORDER BY SpecificationID DESC
            ) discount_spec
            OUTER APPLY (
                SELECT TOP 1 SpecificationValue
                FROM dbo.ProductSpecification
                WHERE ProductID = p.ProductID AND SpecificationName = 'Amazon Original Price'
                ORDER BY SpecificationID DESC
            ) original_price_spec
            WHERE p.IsActive = 1
            GROUP BY p.ProductID, p.ProductName, p.Description, c.CategoryName, b.BrandName, img.ImageURL,
                     rating.SpecificationValue, review_count.SpecificationValue,
                     discount_spec.SpecificationValue, original_price_spec.SpecificationValue
            ORDER BY CASE c.CategoryName
                WHEN 'Smartphones' THEN 1
                WHEN 'Tablets' THEN 2
                WHEN 'Laptops' THEN 3
                WHEN 'Wearables' THEN 4
                WHEN 'Monitors' THEN 5
                WHEN 'TVs' THEN 6
                WHEN 'Desktops' THEN 7
                WHEN 'Styli' THEN 8
                ELSE 99 END,
                CASE WHEN TRY_CONVERT(float, rating.SpecificationValue) IS NULL THEN 1 ELSE 0 END,
                (COALESCE(TRY_CONVERT(float, rating.SpecificationValue), 0) *
                 (COALESCE(TRY_CONVERT(float, review_count.SpecificationValue), 0) /
                  (COALESCE(TRY_CONVERT(float, review_count.SpecificationValue), 0) + 20.0))) DESC,
                COALESCE(TRY_CONVERT(int, review_count.SpecificationValue), 0) DESC,
                p.ProductName, p.ProductID
        """)
        products = []
        for row in cursor.fetchall():
            stock = int(row.TotalStock or 0)
            products.append({
                "ProductID": int(row.ProductID), "ProductName": row.ProductName, "Description": row.Description or "",
                "Category": row.CategoryName or "Other", "Brand": row.BrandName or "Brand not specified",
                "Price": float(row.Price) if row.Price is not None else None,
                "StockQuantity": stock, "StockStatus": stock_status(stock),
                "ImageURL": row.ImageURL,
                "Rating": float(row.Rating) if row.Rating is not None else None,
                "ReviewCount": int(row.ReviewCount) if row.ReviewCount is not None else 0,
                "Discount": float(row.Discount) if row.Discount is not None else 0,
                "OriginalPrice": float(row.OriginalPrice) if row.OriginalPrice is not None else None
            })
        if products:
            product_ids = [item["ProductID"] for item in products]
            placeholders = ",".join("?" for _ in product_ids)
            cursor.execute(f"""
                WITH RankedSpecifications AS (
                    SELECT ProductID, SpecificationName, SpecificationValue,
                           ROW_NUMBER() OVER (PARTITION BY ProductID ORDER BY DisplayOrder, SpecificationID) AS RowNum
                    FROM dbo.ProductSpecification
                    WHERE ProductID IN ({placeholders})
                      AND SpecificationName NOT LIKE 'Amazon %'
                      AND SpecificationName NOT LIKE 'Product Overview%'
                )
                SELECT ProductID, SpecificationName, SpecificationValue
                FROM RankedSpecifications
                WHERE RowNum <= 5
                ORDER BY ProductID, RowNum
            """, product_ids)
            specifications_by_product = {}
            for spec in cursor.fetchall():
                specifications_by_product.setdefault(int(spec.ProductID), []).append({
                    "Name": spec.SpecificationName,
                    "Value": spec.SpecificationValue
                })
            for item in products:
                item["Specifications"] = specifications_by_product.get(item["ProductID"], [])
        return jsonify(products)
    except Exception:
        app.logger.exception("Products API failed")
        return jsonify({"error": "Could not load products from the database."}), 500
    finally:
        close_db(cursor, connection)


@app.route("/api/saved-products", methods=["GET", "PUT"])
def saved_products_api():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "Please sign in to sync your Wishlist and Compare list."}), 401

    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        if request.method == "GET":
            cursor.execute("""
                SELECT CollectionType, ProductID
                FROM dbo.UserProductCollection
                WHERE UserID = ?
                ORDER BY CreatedAt, ProductID
            """, (user_id,))
            result = {"wishlist": [], "compare": []}
            for row in cursor.fetchall():
                key = (row.CollectionType or "").lower()
                if key in result:
                    result[key].append(int(row.ProductID))
            return jsonify(result)

        payload = request.get_json(silent=True) or {}
        wishlist = payload.get("wishlist", [])
        compare = payload.get("compare", [])
        if not isinstance(wishlist, list) or not isinstance(compare, list):
            return jsonify({"error": "Invalid saved-product lists."}), 400
        try:
            wishlist = list(dict.fromkeys(int(value) for value in wishlist))
            compare = list(dict.fromkeys(int(value) for value in compare))
        except (TypeError, ValueError):
            return jsonify({"error": "Product IDs must be integers."}), 400
        if len(compare) > 3:
            return jsonify({"error": "You can compare up to 3 products at a time."}), 400
        all_ids = list(dict.fromkeys(wishlist + compare))
        if all_ids:
            placeholders = ",".join("?" for _ in all_ids)
            cursor.execute(f"SELECT ProductID FROM dbo.Product WHERE IsActive = 1 AND ProductID IN ({placeholders})", all_ids)
            valid_ids = {int(row.ProductID) for row in cursor.fetchall()}
            wishlist = [value for value in wishlist if value in valid_ids]
            compare = [value for value in compare if value in valid_ids]

        cursor.execute("DELETE FROM dbo.UserProductCollection WHERE UserID = ?", (user_id,))
        rows = [(user_id, product_id, "Wishlist") for product_id in wishlist]
        rows += [(user_id, product_id, "Compare") for product_id in compare]
        if rows:
            cursor.executemany("""
                INSERT INTO dbo.UserProductCollection (UserID, ProductID, CollectionType, CreatedAt)
                VALUES (?, ?, ?, SYSDATETIME())
            """, rows)
        connection.commit()
        return jsonify({"success": True, "wishlist": wishlist, "compare": compare})
    except Exception:
        if connection:
            connection.rollback()
        app.logger.exception("Saved products API failed")
        return jsonify({"error": "Could not save your Wishlist and Compare selections."}), 500
    finally:
        close_db(cursor, connection)


@app.route("/product/<int:product_id>")
def product_details(product_id):
    return_to = (request.args.get("return_to") or "").strip()
    # Accept only local relative paths to prevent open redirects.
    if not return_to.startswith("/") or return_to.startswith("//") or "\\" in return_to:
        return_to = url_for("products_page")
    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("""
            SELECT p.ProductID, p.ProductName, p.Description,
                   c.CategoryName, b.BrandName
            FROM dbo.Product p
            LEFT JOIN dbo.Category c ON c.CategoryID = p.CategoryID
            LEFT JOIN dbo.Brand b ON b.BrandID = p.BrandID
            WHERE p.ProductID = ? AND p.IsActive = 1
        """, (product_id,))
        row = cursor.fetchone()
        if not row:
            return render_template("product_details.html", product=None, variants=[], specifications=[], back_url=return_to), 404

        product = {
            "ProductID": int(row.ProductID), "ProductName": row.ProductName,
            "Description": row.Description, "CategoryName": row.CategoryName,
            "BrandName": row.BrandName
        }

        cursor.execute("""
            SELECT v.VariantID, v.SKU, v.Color, v.Storage, v.RAM, v.Size,
                   v.Price, v.StockQuantity,
                   COALESCE(vi.ImageURL, pi.ImageURL) AS ImageURL
            FROM dbo.ProductVariant v
            OUTER APPLY (
                SELECT TOP 1 ImageURL FROM dbo.ProductImage
                WHERE VariantID = v.VariantID
                ORDER BY CASE WHEN IsPrimary = 1 THEN 0 ELSE 1 END, DisplayOrder, ImageID
            ) vi
            OUTER APPLY (
                SELECT TOP 1 ImageURL FROM dbo.ProductImage
                WHERE ProductID = v.ProductID AND VariantID IS NULL
                ORDER BY CASE WHEN IsPrimary = 1 THEN 0 ELSE 1 END, DisplayOrder, ImageID
            ) pi
            WHERE v.ProductID = ? AND v.IsActive = 1
            ORDER BY v.VariantID
        """, (product_id,))
        variants = []
        for item in cursor.fetchall():
            stock = int(item.StockQuantity or 0)
            variants.append({
                "VariantID": int(item.VariantID), "SKU": item.SKU,
                "Color": item.Color, "Storage": item.Storage, "RAM": item.RAM,
                "Size": item.Size, "Price": float(item.Price) if item.Price is not None else None,
                "StockQuantity": stock, "StockStatus": stock_status(stock), "ImageURL": item.ImageURL
            })

        cursor.execute("""
            SELECT SpecificationName, SpecificationValue
            FROM dbo.ProductSpecification
            WHERE ProductID = ?
            ORDER BY DisplayOrder, SpecificationID
        """, (product_id,))
        specifications = []
        for spec in cursor.fetchall():
            spec_name = (spec.SpecificationName or '').strip()
            # Amazon's enriched feed prefixes overview attributes with this label;
            # show the actual attribute name only in the specifications list.
            if spec_name.lower().startswith('product overview /'):
                spec_name = spec_name.split('/', 1)[1].strip()
            elif spec_name.lower().startswith('product overview '):
                spec_name = spec_name[len('product overview '):].strip()
            elif spec_name.lower() == 'product overview':
                continue
            if spec_name.lower() in ('amazon rating', 'amazon review count'):
                continue
            if spec_name and not any(existing["name"].lower() == spec_name.lower() for existing in specifications):
                specifications.append({"name": spec_name, "value": spec.SpecificationValue})

        product_image = next((v["ImageURL"] for v in variants if v.get("ImageURL")), None)
        if not product_image:
            cursor.execute("""
                SELECT TOP 1 ImageURL FROM dbo.ProductImage
                WHERE ProductID = ?
                ORDER BY CASE WHEN IsPrimary = 1 THEN 0 ELSE 1 END, DisplayOrder, ImageID
            """, (product_id,))
            image_row = cursor.fetchone()
            product_image = image_row.ImageURL if image_row else None
        product["ImageURL"] = product_image
        product["Price"] = min((v["Price"] for v in variants if v["Price"] is not None), default=None)
        product["StockQuantity"] = sum(v["StockQuantity"] for v in variants)
        product["StockStatus"] = stock_status(product["StockQuantity"])
        return render_template("product_details.html", product=product, variants=variants, specifications=specifications, back_url=return_to)
    except Exception:
        app.logger.exception("Product details failed for product %s", product_id)
        return "Something went wrong while loading this product.", 500
    finally:
        close_db(cursor, connection)


@app.route("/add-to-cart", methods=["POST"])
def add_to_cart():
    variant_id = request.form.get("variant_id", type=int)
    quantity = request.form.get("quantity", default=1, type=int)
    if not variant_id or not quantity or quantity < 1:
        flash("Choose a valid product option and quantity.", "error")
        return redirect(request.referrer or url_for("index"))

    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("""
            SELECT v.VariantID, v.ProductID, v.Price, v.StockQuantity,
                   p.ProductName, v.Color, v.Storage
            FROM dbo.ProductVariant v
            INNER JOIN dbo.Product p ON p.ProductID = v.ProductID
            WHERE v.VariantID = ? AND v.IsActive = 1 AND p.IsActive = 1
        """, (variant_id,))
        variant = cursor.fetchone()
        if not variant:
            flash("This product option is no longer available.", "error")
            return redirect(url_for("index"))
        if variant.Price is None:
            flash("This product option has no price set.", "error")
            return redirect(url_for("product_details", product_id=variant.ProductID))
        if int(variant.StockQuantity or 0) < quantity:
            flash(f"Only {int(variant.StockQuantity or 0)} item(s) are currently available.", "error")
            return redirect(url_for("product_details", product_id=variant.ProductID))

        cart_id = get_or_create_cart(cursor)
        cursor.execute("""
            SELECT CartItemID, Quantity FROM dbo.CartItem WITH (UPDLOCK, HOLDLOCK)
            WHERE CartID = ? AND VariantID = ?
        """, (cart_id, variant_id))
        existing = cursor.fetchone()
        new_quantity = quantity + (int(existing.Quantity) if existing else 0)
        if new_quantity > int(variant.StockQuantity):
            connection.rollback()
            flash(f"Your cart quantity would exceed available stock ({variant.StockQuantity}).", "error")
            return redirect(url_for("product_details", product_id=variant.ProductID))
        if existing:
            cursor.execute("UPDATE dbo.CartItem SET Quantity = ? WHERE CartItemID = ?", (new_quantity, existing.CartItemID))
        else:
            cursor.execute("INSERT INTO dbo.CartItem (CartID, VariantID, Quantity, AddedAt) VALUES (?, ?, ?, SYSDATETIME())", (cart_id, variant_id, quantity))
        cursor.execute("UPDATE dbo.Cart SET UpdatedAt = SYSDATETIME() WHERE CartID = ?", (cart_id,))
        connection.commit()
        flash("Product added to your cart.", "success")
        return redirect(url_for("cart"))
    except Exception:
        if connection:
            connection.rollback()
        app.logger.exception("Add to cart failed")
        flash("Could not add this product to your cart.", "error")
        return redirect(request.referrer or url_for("index"))
    finally:
        close_db(cursor, connection)


@app.route("/cart")
def cart():
    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cart_id = current_cart_id(cursor, create=False)
        cart_items = []
        if cart_id:
            cursor.execute("""
                SELECT ci.CartItemID, ci.VariantID, ci.Quantity,
                       v.Price, v.Color, v.Storage, v.RAM, v.Size, v.StockQuantity,
                       p.ProductID, p.ProductName,
                       COALESCE(vi.ImageURL, pi.ImageURL) AS ImageURL
                FROM dbo.CartItem ci
                INNER JOIN dbo.ProductVariant v ON v.VariantID = ci.VariantID
                INNER JOIN dbo.Product p ON p.ProductID = v.ProductID
                OUTER APPLY (
                    SELECT TOP 1 ImageURL FROM dbo.ProductImage
                    WHERE VariantID = v.VariantID
                    ORDER BY CASE WHEN IsPrimary = 1 THEN 0 ELSE 1 END, DisplayOrder, ImageID
                ) vi
                OUTER APPLY (
                    SELECT TOP 1 ImageURL FROM dbo.ProductImage
                    WHERE ProductID = p.ProductID AND VariantID IS NULL
                    ORDER BY CASE WHEN IsPrimary = 1 THEN 0 ELSE 1 END, DisplayOrder, ImageID
                ) pi
                WHERE ci.CartID = ?
                ORDER BY ci.AddedAt DESC
            """, (cart_id,))
            for row in cursor.fetchall():
                cart_items.append({
                    "key": int(row.CartItemID), "variant_id": int(row.VariantID),
                    "product_id": int(row.ProductID), "name": row.ProductName,
                    "color": row.Color, "storage": row.Storage, "ram": row.RAM, "size": row.Size,
                    "price": float(row.Price or 0), "image": row.ImageURL,
                    "quantity": int(row.Quantity), "stock": int(row.StockQuantity or 0)
                })
        total = sum(item["price"] * item["quantity"] for item in cart_items)
        return render_template("cart.html", cart_items=cart_items, total=total)
    except Exception:
        app.logger.exception("Cart load failed")
        flash("Could not load your cart. Please try again.", "error")
        return render_template("cart.html", cart_items=[], total=0), 500
    finally:
        close_db(cursor, connection)


@app.route("/update-cart", methods=["POST"])
def update_cart():
    item_id = request.form.get("item_key", request.form.get("key"), type=int)
    quantity = request.form.get("quantity", type=int)
    if not item_id or not quantity or quantity < 1:
        flash("Enter a valid quantity.", "error")
        return redirect(url_for("cart"))

    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cart_id = current_cart_id(cursor)
        if not cart_id:
            flash("Your cart is empty.", "error")
            return redirect(url_for("cart"))
        cursor.execute("""
            SELECT ci.CartItemID, v.StockQuantity
            FROM dbo.CartItem ci
            INNER JOIN dbo.ProductVariant v ON v.VariantID = ci.VariantID
            WHERE ci.CartItemID = ? AND ci.CartID = ? AND v.IsActive = 1
        """, (item_id, cart_id))
        row = cursor.fetchone()
        if not row:
            flash("Cart item was not found.", "error")
        elif quantity > int(row.StockQuantity or 0):
            flash(f"Only {int(row.StockQuantity or 0)} item(s) are available.", "error")
        else:
            cursor.execute("UPDATE dbo.CartItem SET Quantity = ? WHERE CartItemID = ?", (quantity, item_id))
            cursor.execute("UPDATE dbo.Cart SET UpdatedAt = SYSDATETIME() WHERE CartID = ?", (cart_id,))
            connection.commit()
            flash("Cart updated.", "success")
    except Exception:
        if connection:
            connection.rollback()
        app.logger.exception("Cart update failed")
        flash("Could not update the cart.", "error")
    finally:
        close_db(cursor, connection)
    return redirect(url_for("cart"))


@app.route("/remove-from-cart", methods=["POST"])
def remove_from_cart():
    item_id = request.form.get("item_key", request.form.get("key"), type=int)
    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cart_id = current_cart_id(cursor)
        if cart_id and item_id:
            cursor.execute("DELETE FROM dbo.CartItem WHERE CartItemID = ? AND CartID = ?", (item_id, cart_id))
            cursor.execute("UPDATE dbo.Cart SET UpdatedAt = SYSDATETIME() WHERE CartID = ?", (cart_id,))
            connection.commit()
        flash("Product removed from your cart.", "success")
    except Exception:
        if connection:
            connection.rollback()
        app.logger.exception("Remove from cart failed")
        flash("Could not remove this item.", "error")
    finally:
        close_db(cursor, connection)
    return redirect(url_for("cart"))


@app.errorhandler(404)
def not_found(_error):
    return render_template("index.html"), 404


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")
