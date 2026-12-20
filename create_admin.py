from getpass import getpass
from werkzeug.security import generate_password_hash
from db import get_connection

print("\nTechWorld — Create / Reset Administrator Account\n")
name = input("Admin full name: ").strip()
email = input("Admin email: ").strip().lower()
password = getpass("Admin password (minimum 8 characters): ")
confirm = getpass("Confirm password: ")

if not name or len(name) > 150 or not email or len(email) > 254:
    raise SystemExit("A valid name and email are required.")
if len(password) < 8:
    raise SystemExit("Password must contain at least 8 characters.")
if password != confirm:
    raise SystemExit("Passwords do not match.")

connection = get_connection()
cursor = connection.cursor()
try:
    cursor.execute("SELECT UserID, Role FROM dbo.[User] WHERE LOWER(Email)=?", (email,))
    existing = cursor.fetchone()
    if existing:
        if (existing.Role or "").lower() != "admin":
            raise SystemExit("This email already belongs to a customer account. Use a different email for the administrator.")
        cursor.execute("UPDATE dbo.[User] SET FullName=?,PasswordHash=?,IsActive=1 WHERE UserID=?",
                       (name,generate_password_hash(password),existing.UserID))
        connection.commit()
        print("\nExisting admin account updated. Your new password is ready to use.")
    else:
        cursor.execute("""INSERT INTO dbo.[User] (FullName,Email,PasswordHash,Role,IsActive,CreatedAt)
            VALUES (?,?,?,'Admin',1,SYSDATETIME())""", (name,email,generate_password_hash(password)))
        connection.commit()
        print("\nAdmin account created successfully.")
    print("Open the TechWorld Login page and sign in using this email and password.")
    print("You will be redirected automatically to the Admin Dashboard.\n")
except SystemExit:
    connection.rollback()
    raise
except Exception as exc:
    connection.rollback()
    print("Could not create admin account:", exc)
    raise
finally:
    cursor.close()
    connection.close()
