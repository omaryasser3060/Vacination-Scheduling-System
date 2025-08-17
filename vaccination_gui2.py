import tkinter as tk
from tkinter import messagebox, simpledialog, scrolledtext
import os
import re

# --- File Paths ---
USER_INFO_FILE = "List_of_user_information.txt"
USER_CREDENTIALS_FILE = "List_of_user_emails_and_passwords.txt"
USER_RESERVATION_FILE = "List_of_user_reservation_date.txt"
ADMIN_INFO_FILE = "List_of_admin_information.txt"
ADMIN_CREDENTIALS_FILE = "List_of_admin_emails_and_passwords.txt"
CENTER_INFO_FILE = "List_of_Vaccination_Center_information.txt"

# --- Ensure Files Exist ---
def ensure_file_exists(filepath):
    if not os.path.exists(filepath):
        try:
            with open(filepath, 'w') as f:
                pass # Just create the file
            print(f"Created missing file: {filepath}")
        except IOError as e:
            print(f"Error creating file {filepath}: {e}")
            # Handle error appropriately, maybe exit or show error message
            messagebox.showerror("File Error", f"Could not create necessary file: {filepath}\n{e}")
            # Depending on severity, might want to exit
            # exit()

def initialize_files():
    files_to_check = [
        USER_INFO_FILE, USER_CREDENTIALS_FILE, USER_RESERVATION_FILE,
        ADMIN_INFO_FILE, ADMIN_CREDENTIALS_FILE, CENTER_INFO_FILE
    ]
    for f in files_to_check:
        ensure_file_exists(f)

# --- Helper Functions ---
def read_file_content(filepath):
    try:
        with open(filepath, "r") as f:
            return f.read()
    except IOError as e:
        messagebox.showerror("File Read Error", f"Could not read file: {filepath}\n{e}")
        return ""

def append_to_file(filepath, content):
    try:
        with open(filepath, "a") as f:
            f.write(content)
            f.write("\n" + "_" * 100 + "\n")
    except IOError as e:
        messagebox.showerror("File Write Error", f"Could not write to file: {filepath}\n{e}")

def write_file_content(filepath, content):
     try:
        with open(filepath, "w") as f:
            f.write(content)
     except IOError as e:
        messagebox.showerror("File Write Error", f"Could not write to file: {filepath}\n{e}")

def validate_email(email):
    return email and re.match(r"[^@]+@[^@]+\.(com|net|org)$", email) and email.endswith(("@gmail.com", "@yahoo.com", "@outlook.com"))

def validate_password(password):
    return len(password) >= 8 and any(char.isalpha() for char in password) and any(char.isdigit() for char in password)

def check_email_exists(email, filepath):
    content = read_file_content(filepath)
    return f"Email: {email}\n" in content

def check_credentials(email, password, filepath):
    content = read_file_content(filepath)
    # Check for both email and password on consecutive lines potentially
    # A more robust check would parse the file structure better
    return f"Email: {email}\n" in content and f"Password: {password}\n" in content

def check_id_exists(user_id, filepath, id_prefix="User ID: "):
    content = read_file_content(filepath)
    return f"{id_prefix}{user_id}\n" in content

def get_user_info_by_id(user_id, filepath=USER_INFO_FILE):
    content = read_file_content(filepath)
    match_str = f"User ID: {user_id}\n"
    if match_str in content:
        start_index = content.find(match_str)
        # Find the start of the record (likely "Full Name:")
        record_start = content.rfind("Full Name:", 0, start_index)
        if record_start == -1: record_start = start_index # Fallback if format varies
        end_index = content.find("_" * 100, start_index)
        if end_index == -1: end_index = len(content) # If no separator at end
        return content[record_start:end_index].strip()
    return None

def get_center_info_by_id(center_id, filepath=CENTER_INFO_FILE):
    content = read_file_content(filepath)
    match_str = f"Vaccination Center id: {center_id}\n"
    if match_str in content:
        start_index = content.find(match_str)
        record_start = content.rfind("Name of the vaccination center:", 0, start_index)
        if record_start == -1: record_start = start_index
        end_index = content.find("_" * 100, start_index)
        if end_index == -1: end_index = len(content)
        return content[record_start:end_index].strip()
    return None

def get_center_info_by_name(center_name, filepath=CENTER_INFO_FILE):
    content = read_file_content(filepath)
    match_str = f"Name of the vaccination center: {center_name}\n"
    if match_str in content:
        start_index = content.find(match_str)
        end_index = content.find("_" * 100, start_index)
        if end_index == -1: end_index = len(content)
        return content[start_index:end_index].strip()
    return None

def get_reservation_info_by_id(user_id, filepath=USER_RESERVATION_FILE):
    content = read_file_content(filepath)
    match_str = f"User ID: {user_id}\n"
    if match_str in content:
        start_index = content.find(match_str)
        record_start = content.rfind("Full Name:", 0, start_index)
        if record_start == -1: record_start = start_index
        end_index = content.find("_" * 100, start_index)
        if end_index == -1: end_index = len(content)
        return content[record_start:end_index].strip()
    return None


# --- GUI Application Class ---
class VaccinationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Vaccination Scheduling System")
        self.root.geometry("600x450") # Adjusted size

        initialize_files() # Ensure files exist at startup

        self.current_frame = None
        self.logged_in_user_email = None # Store logged in user email
        self.logged_in_user_id = None # Store logged in user ID
        self.logged_in_admin_email = None # Store logged in admin email

        self.show_initial_screen()

    def clear_frame(self):
        if self.current_frame:
            self.current_frame.destroy()
        self.current_frame = tk.Frame(self.root, padx=20, pady=20)
        self.current_frame.pack(fill="both", expand=True)

    # --- Initial Screen ---
    def show_initial_screen(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Welcome!", font=("Arial", 18)).pack(pady=10)
        tk.Label(self.current_frame, text="Register or Login as:", font=("Arial", 12)).pack(pady=5)

        tk.Button(self.current_frame, text="User", command=self.show_user_auth_options, width=20).pack(pady=5)
        tk.Button(self.current_frame, text="Admin", command=self.show_admin_auth_options, width=20).pack(pady=5)
        tk.Button(self.current_frame, text="Exit", command=self.root.quit, width=20).pack(pady=10)

    # --- User Authentication ---
    def show_user_auth_options(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="User Portal", font=("Arial", 16)).pack(pady=10)
        tk.Button(self.current_frame, text="Sign Up", command=self.show_user_signup, width=20).pack(pady=5)
        tk.Button(self.current_frame, text="Login", command=self.show_user_login, width=20).pack(pady=5)
        tk.Button(self.current_frame, text="Back", command=self.show_initial_screen, width=20).pack(pady=10)

    def show_user_signup(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="User Sign Up", font=("Arial", 16)).pack(pady=10)

        fields = ["First Name", "Second Name", "Third Name", "Fourth Name", "User ID",
                  "Phone Number (11 digits)", "National ID (14 digits)", "Email", "Password", "Confirm Password"]
        entries = {}

        form_frame = tk.Frame(self.current_frame)
        form_frame.pack(pady=5)

        for i, field in enumerate(fields):
            tk.Label(form_frame, text=field + ":").grid(row=i, column=0, sticky="w", padx=5, pady=2)
            entry = tk.Entry(form_frame, show="*" if "Password" in field else "", width=30)
            entry.grid(row=i, column=1, padx=5, pady=2)
            entries[field] = entry

        def submit_signup():
            values = {field: entry.get() for field, entry in entries.items()}

            # Basic Validation
            if not all(values.values()):
                messagebox.showerror("Error", "All fields are required.")
                return
            if not values["User ID"].isdigit():
                 messagebox.showerror("Error", "User ID must be a number.")
                 return
            if not values["Phone Number (11 digits)"].isdigit() or len(values["Phone Number (11 digits)"]) != 11:
                messagebox.showerror("Error", "Invalid Phone Number (must be 11 digits).")
                return
            if not values["National ID (14 digits)"].isdigit() or len(values["National ID (14 digits)"]) != 14:
                messagebox.showerror("Error", "Invalid National ID (must be 14 digits).")
                return
            if not validate_email(values["Email"]):
                messagebox.showerror("Error", "Invalid Email format or domain.")
                return
            if check_email_exists(values["Email"], USER_CREDENTIALS_FILE):
                 messagebox.showerror("Error", "Email already registered.")
                 return
            if not validate_password(values["Password"]):
                messagebox.showerror("Error", "Password must be at least 8 characters with letters and numbers.")
                return
            if values["Password"] != values["Confirm Password"]:
                messagebox.showerror("Error", "Passwords do not match.")
                return
            if check_id_exists(values["User ID"], USER_INFO_FILE):
                 messagebox.showerror("Error", "User ID already exists.")
                 return

            # Format data
            full_name = f"{values['First Name']} {values['Second Name']} {values['Third Name']} {values['Fourth Name']}"
            user_info = (
                f"Full Name: {full_name}\n"
                f"User ID: {values['User ID']}\n"
                f"Phone Number: {values['Phone Number (11 digits)']}\n"
                f"National ID: {values['National ID (14 digits)']}\n"
                f"Email: {values['Email']}"
                # Reservation info added later
            )
            user_credentials = (
                f"Email: {values['Email']}\n"
                f"Password: {values['Password']}"
            )
            user_reservation_base = (
                 f"Full Name: {full_name}\n"
                 f"User ID: {values['User ID']}"
                 # Reservation date added later by admin
            )

            # Save data
            append_to_file(USER_INFO_FILE, user_info)
            append_to_file(USER_CREDENTIALS_FILE, user_credentials)
            # Overwrite/Create reservation file with basic info
            # Original code used 'w', which overwrites. Let's stick to that logic.
            # A better approach might be append if exists, or check ID first.
            # For simplicity matching original:
            write_file_content(USER_RESERVATION_FILE, user_reservation_base + "\n" + "_" * 100 + "\n")


            messagebox.showinfo("Success", f"Welcome {values['First Name']}! Registration successful.")
            self.logged_in_user_email = values['Email'] # Auto-login after signup
            self.logged_in_user_id = values['User ID']
            self.show_user_menu()

        tk.Button(self.current_frame, text="Sign Up", command=submit_signup, width=20).pack(pady=10)
        tk.Button(self.current_frame, text="Back", command=self.show_user_auth_options, width=20).pack(pady=5)

    def show_user_login(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="User Login", font=("Arial", 16)).pack(pady=10)

        tk.Label(self.current_frame, text="Email:").pack()
        email_entry = tk.Entry(self.current_frame, width=30)
        email_entry.pack(pady=2)

        tk.Label(self.current_frame, text="Password:").pack()
        password_entry = tk.Entry(self.current_frame, show="*", width=30)
        password_entry.pack(pady=2)

        def submit_login():
            email = email_entry.get()
            password = password_entry.get()

            if not email or not password:
                messagebox.showerror("Error", "Email and Password are required.")
                return

            if check_credentials(email, password, USER_CREDENTIALS_FILE):
                messagebox.showinfo("Success", "Login successful!")
                self.logged_in_user_email = email
                # Need to retrieve User ID associated with this email
                user_data = read_file_content(USER_INFO_FILE)
                email_marker = f"Email: {email}"
                if email_marker in user_data:
                    email_pos = user_data.find(email_marker)
                    id_pos_start = user_data.rfind("User ID: ", 0, email_pos)
                    if id_pos_start != -1:
                        id_pos_end = user_data.find("\n", id_pos_start)
                        user_id_line = user_data[id_pos_start:id_pos_end]
                        self.logged_in_user_id = user_id_line.split(":")[1].strip()
                    else:
                        # Fallback or error - couldn't find User ID reliably
                        messagebox.showerror("Error", "Could not retrieve User ID. Data file might be corrupt.")
                        self.logged_in_user_email = None # Clear login state
                        return
                else:
                     messagebox.showerror("Error", "Could not find user details. Data file might be corrupt.")
                     self.logged_in_user_email = None # Clear login state
                     return

                self.show_user_menu()
            else:
                messagebox.showerror("Error", "Invalid email or password.")

        tk.Button(self.current_frame, text="Login", command=submit_login, width=20).pack(pady=10)
        tk.Button(self.current_frame, text="Back", command=self.show_user_auth_options, width=20).pack(pady=5)

    # --- User Menu ---
    def show_user_menu(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="User Menu", font=("Arial", 16)).pack(pady=10)

        tk.Button(self.current_frame, text="View Vaccination Centers", command=self.view_vaccination_centers, width=30).pack(pady=5)
        tk.Button(self.current_frame, text="Reserve Vaccination", command=self.reserve_vaccination, width=30).pack(pady=5)
        tk.Button(self.current_frame, text="View Your Reservation Date", command=self.view_reservation_date, width=30).pack(pady=5)
        tk.Button(self.current_frame, text="Logout", command=self.logout, width=30).pack(pady=10)

    def view_vaccination_centers(self):
        content = read_file_content(CENTER_INFO_FILE)
        if not content.strip():
             display_text = "No vaccination centers listed yet."
        else:
            # Filter lines like original code
            lines = content.splitlines()
            filtered_lines = [line for line in lines if "Name of the vaccination center" in line or \
                              "Vaccination Center id" in line or \
                              "Vaccination Center address" in line or \
                              "List of vaccines available at the center" in line or \
                              line.strip().startswith("_")]
            display_text = "\n".join(filtered_lines)
            if not display_text.strip(): # If filtering removed everything meaningful
                 display_text = "No vaccination centers listed yet."


        # Show in a new window with scrollbar
        display_window = tk.Toplevel(self.root)
        display_window.title("Vaccination Centers")
        display_window.geometry("500x400")
        text_area = scrolledtext.ScrolledText(display_window, wrap=tk.WORD, width=60, height=20)
        text_area.pack(padx=10, pady=10, fill="both", expand=True)
        text_area.insert(tk.INSERT, display_text)
        text_area.config(state=tk.DISABLED) # Make read-only
        tk.Button(display_window, text="Close", command=display_window.destroy).pack(pady=5)

    def reserve_vaccination(self):
        if not self.logged_in_user_id:
             messagebox.showerror("Error", "You must be logged in to make a reservation.")
             return

        # Simple dialogs for input
        center_id = simpledialog.askstring("Input", "Enter Vaccination Center ID:", parent=self.root)
        if not center_id or not center_id.isdigit():
            messagebox.showerror("Error", "Invalid Center ID.")
            return

        vaccine_name = simpledialog.askstring("Input", "Enter Vaccine Name:", parent=self.root)
        if not vaccine_name: # Basic check, original used isalpha() which might be too strict
            messagebox.showerror("Error", "Vaccine Name cannot be empty.")
            return

        # Validate User ID (already logged in, but double check file)
        if not check_id_exists(self.logged_in_user_id, USER_INFO_FILE):
             messagebox.showerror("Error", f"User ID {self.logged_in_user_id} not found in records.")
             return

        # Validate Center ID
        if not check_id_exists(center_id, CENTER_INFO_FILE, id_prefix="Vaccination Center id: "):
             messagebox.showerror("Error", f"Vaccination Center ID {center_id} not found.")
             return

        # Update user info file with reservation details
        user_data = read_file_content(USER_INFO_FILE)
        user_id_marker = f"User ID: {self.logged_in_user_id}\n"
        user_record_start = user_data.find(user_id_marker)

        if user_record_start != -1:
            # Find the end of this user's record
            user_record_end = user_data.find("_" * 100, user_record_start)
            if user_record_end == -1: user_record_end = len(user_data) # Handle last record case

            # Extract the specific user's block
            user_block = user_data[user_record_start:user_record_end]

            # Construct reservation string
            reservation_details = f"Reserve Vaccination: [User ID: {self.logged_in_user_id}, Vaccination Center ID: {center_id}, Vaccine Name: {vaccine_name}]"

            # Check if reservation already exists to avoid duplicates (optional enhancement)
            if "Reserve Vaccination:" in user_block:
                 # Replace existing reservation or append? Original code implies replacement within block.
                 # Let's append the new reservation detail within the block for simplicity.
                 # A better approach would be structured data (JSON, DB).
                 # For now, just append the line before the separator.
                 # Find the last newline before the end of the block
                 last_newline = user_block.rfind('\n')
                 if last_newline != -1:
                      updated_block = user_block[:last_newline+1] + reservation_details + "\n" + user_block[last_newline+1:]
                 else: # Should not happen if format is consistent
                      updated_block = user_block + "\n" + reservation_details
            else:
                 # Append reservation details to the user block
                 updated_block = user_block.strip() + "\n" + reservation_details

            # Replace the old block with the updated block in the full data
            # Need to find the *start* of the block (e.g., "Full Name:")
            block_start_marker = user_data.rfind("Full Name:", 0, user_record_start)
            if block_start_marker == -1: block_start_marker = user_record_start # Fallback

            original_full_block = user_data[block_start_marker:user_record_end]
            updated_user_data = user_data.replace(original_full_block, updated_block.strip()) # Use strip to avoid extra newlines

            # Write the modified data back
            write_file_content(USER_INFO_FILE, updated_user_data)
            messagebox.showinfo("Success", "Reservation successful.")
        else:
            messagebox.showerror("Error", "Could not find user record to update reservation.")


    def view_reservation_date(self):
         if not self.logged_in_user_id:
             messagebox.showerror("Error", "You must be logged in to view reservation dates.")
             return

         reservation_info = get_reservation_info_by_id(self.logged_in_user_id)

         if reservation_info:
             # Show in a new window
             display_window = tk.Toplevel(self.root)
             display_window.title("Your Reservation Details")
             display_window.geometry("400x300")
             text_area = scrolledtext.ScrolledText(display_window, wrap=tk.WORD, width=50, height=15)
             text_area.pack(padx=10, pady=10, fill="both", expand=True)
             text_area.insert(tk.INSERT, reservation_info)
             text_area.config(state=tk.DISABLED)
             tk.Button(display_window, text="Close", command=display_window.destroy).pack(pady=5)
         else:
             messagebox.showinfo("Info", f"No reservation data found for User ID {self.logged_in_user_id}.")


    # --- Admin Authentication ---
    def show_admin_auth_options(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Admin Portal", font=("Arial", 16)).pack(pady=10)
        tk.Button(self.current_frame, text="Sign Up", command=self.show_admin_signup, width=20).pack(pady=5)
        tk.Button(self.current_frame, text="Login", command=self.show_admin_login, width=20).pack(pady=5)
        tk.Button(self.current_frame, text="Back", command=self.show_initial_screen, width=20).pack(pady=10)

    def show_admin_signup(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Admin Sign Up", font=("Arial", 16)).pack(pady=10)

        fields = ["First Name", "Second Name", "Third Name", "Fourth Name", "Admin ID",
                  "Email", "Password", "Confirm Password"]
        entries = {}

        form_frame = tk.Frame(self.current_frame)
        form_frame.pack(pady=5)

        for i, field in enumerate(fields):
            tk.Label(form_frame, text=field + ":").grid(row=i, column=0, sticky="w", padx=5, pady=2)
            entry = tk.Entry(form_frame, show="*" if "Password" in field else "", width=30)
            entry.grid(row=i, column=1, padx=5, pady=2)
            entries[field] = entry

        def submit_signup():
            values = {field: entry.get() for field, entry in entries.items()}

            # Basic Validation
            if not all(values.values()):
                messagebox.showerror("Error", "All fields are required.")
                return
            if not values["Admin ID"].isdigit():
                 messagebox.showerror("Error", "Admin ID must be a number.")
                 return
            if not validate_email(values["Email"]):
                messagebox.showerror("Error", "Invalid Email format or domain.")
                return
            if check_email_exists(values["Email"], ADMIN_CREDENTIALS_FILE):
                 messagebox.showerror("Error", "Email already registered for an admin.")
                 return
            if not validate_password(values["Password"]):
                messagebox.showerror("Error", "Password must be at least 8 characters with letters and numbers.")
                return
            if values["Password"] != values["Confirm Password"]:
                messagebox.showerror("Error", "Passwords do not match.")
                return
            # Check Admin ID uniqueness (using ADMIN_INFO_FILE)
            if check_id_exists(values["Admin ID"], ADMIN_INFO_FILE, id_prefix="User ID: "): # Original code used "User ID" for admin too
                 messagebox.showerror("Error", "Admin ID already exists.")
                 return

            # Format data
            full_name = f"{values['First Name']} {values['Second Name']} {values['Third Name']} {values['Fourth Name']}"
            admin_info = (
                f"Full Name: {full_name}\n"
                f"User ID: {values['Admin ID']}\n" # Original code used "User ID" key
                f"Email: {values['Email']}"
            )
            admin_credentials = (
                f"Email: {values['Email']}\n"
                f"Password: {values['Password']}"
            )

            # Save data
            append_to_file(ADMIN_INFO_FILE, admin_info)
            append_to_file(ADMIN_CREDENTIALS_FILE, admin_credentials)

            messagebox.showinfo("Success", f"Welcome Admin {values['First Name']}! Registration successful.")
            self.logged_in_admin_email = values['Email'] # Auto-login after signup
            self.show_admin_menu()

        tk.Button(self.current_frame, text="Sign Up", command=submit_signup, width=20).pack(pady=10)
        tk.Button(self.current_frame, text="Back", command=self.show_admin_auth_options, width=20).pack(pady=5)


    def show_admin_login(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Admin Login", font=("Arial", 16)).pack(pady=10)

        tk.Label(self.current_frame, text="Email:").pack()
        email_entry = tk.Entry(self.current_frame, width=30)
        email_entry.pack(pady=2)

        tk.Label(self.current_frame, text="Password:").pack()
        password_entry = tk.Entry(self.current_frame, show="*", width=30)
        password_entry.pack(pady=2)

        def submit_login():
            email = email_entry.get()
            password = password_entry.get()

            if not email or not password:
                messagebox.showerror("Error", "Email and Password are required.")
                return

            if check_credentials(email, password, ADMIN_CREDENTIALS_FILE):
                messagebox.showinfo("Success", "Admin Login successful!")
                self.logged_in_admin_email = email
                self.show_admin_menu()
            else:
                messagebox.showerror("Error", "Invalid admin email or password.")

        tk.Button(self.current_frame, text="Login", command=submit_login, width=20).pack(pady=10)
        tk.Button(self.current_frame, text="Back", command=self.show_admin_auth_options, width=20).pack(pady=5)

    # --- Admin Menu ---
    def show_admin_menu(self):
        self.clear_frame()
        tk.Label(self.current_frame, text="Admin Menu", font=("Arial", 16)).pack(pady=10)

        tk.Button(self.current_frame, text="Add Vaccination Center", command=self.add_vaccination_center, width=30).pack(pady=5)
        tk.Button(self.current_frame, text="Remove Vaccination Center", command=self.remove_vaccination_center, width=30).pack(pady=5)
        tk.Button(self.current_frame, text="Search Vaccination Center", command=self.search_vaccination_center, width=30).pack(pady=5)
        tk.Button(self.current_frame, text="List Registered Users", command=self.list_registered_users, width=30).pack(pady=5)
        tk.Button(self.current_frame, text="Add Reservation Date for User", command=self.add_reservation_date, width=30).pack(pady=5)
        tk.Button(self.current_frame, text="Logout", command=self.logout, width=30).pack(pady=10)

    def add_vaccination_center(self):
        # Use a Toplevel window for the form
        add_window = tk.Toplevel(self.root)
        add_window.title("Add Vaccination Center")
        add_window.geometry("400x300")

        fields = ["Center Name", "Center ID", "Address", "Available Vaccines (comma-sep)"]
        entries = {}

        form_frame = tk.Frame(add_window, padx=10, pady=10)
        form_frame.pack(pady=5, fill="x")

        for i, field in enumerate(fields):
            tk.Label(form_frame, text=field + ":").grid(row=i, column=0, sticky="w", padx=5, pady=3)
            entry = tk.Entry(form_frame, width=35)
            entry.grid(row=i, column=1, padx=5, pady=3)
            entries[field] = entry

        def submit_add():
            values = {field: entry.get() for field, entry in entries.items()}

            if not all(values.values()):
                messagebox.showerror("Error", "All fields are required.", parent=add_window)
                return
            if not values["Center ID"].isdigit():
                messagebox.showerror("Error", "Center ID must be a number.", parent=add_window)
                return
            # Check Center ID uniqueness
            if check_id_exists(values["Center ID"], CENTER_INFO_FILE, id_prefix="Vaccination Center id: "):
                 messagebox.showerror("Error", "Vaccination Center ID already exists.", parent=add_window)
                 return

            # Format data (match original file format)
            center_info = (
                f"Name of the vaccination center: {values['Center Name']}\n"
                f"Vaccination Center id: {values['Center ID']}\n"
                f"Vaccination Center address: {values['Address']}\n"
                f"List of vaccines available at the center: [{', '.join(v.strip() for v in values['Available Vaccines (comma-sep)'].split(','))}]" # Format list like original
            )

            append_to_file(CENTER_INFO_FILE, center_info)
            messagebox.showinfo("Success", "Vaccination Center added successfully.", parent=add_window)
            add_window.destroy()

        tk.Button(add_window, text="Add Center", command=submit_add, width=15).pack(pady=10)
        tk.Button(add_window, text="Cancel", command=add_window.destroy, width=15).pack(pady=5)


    def remove_vaccination_center(self):
        center_id_to_remove = simpledialog.askstring("Remove Center", "Enter Vaccination Center ID to remove:", parent=self.root)

        if not center_id_to_remove or not center_id_to_remove.isdigit():
            messagebox.showerror("Error", "Invalid Center ID.")
            return

        center_id_to_remove = int(center_id_to_remove) # Convert to int for comparison if needed, though file uses string
        center_data = read_file_content(CENTER_INFO_FILE)
        lines = center_data.splitlines()

        index_to_remove = -1
        id_marker = f"Vaccination Center id: {center_id_to_remove}"

        for i, line in enumerate(lines):
            if id_marker in line:
                index_to_remove = i
                break

        if index_to_remove != -1:
            # Find the start and end of the record block based on separators or structure
            # Original code removed lines around the ID line, assuming a fixed structure.
            # Let's find the preceding "Name:" line and the following "____" line.
            start_index = -1
            for j in range(index_to_remove - 1, -2, -1): # Search backwards for Name or separator
                 if j < 0 or "Name of the vaccination center:" in lines[j] or lines[j].strip().startswith("_"):
                     start_index = j + 1
                     break
            if start_index == -1: start_index = 0 # Fallback

            end_index = -1
            for j in range(index_to_remove + 1, len(lines) + 1): # Search forwards for separator
                 if j == len(lines) or lines[j].strip().startswith("_"):
                     end_index = j + 1 # Include the separator line for removal
                     break
            if end_index == -1: end_index = len(lines) # Fallback

            # Remove the block
            del lines[start_index:end_index]

            # Write back the modified data
            write_file_content(CENTER_INFO_FILE, "\n".join(lines) + "\n") # Add trailing newline if needed
            messagebox.showinfo("Success", f"Vaccination Center with ID {center_id_to_remove} removed.")
        else:
            messagebox.showerror("Error", f"Vaccination Center with ID {center_id_to_remove} not found.")


    def search_vaccination_center(self):
        search_name = simpledialog.askstring("Search Center", "Enter Vaccination Center Name to search:", parent=self.root)

        if not search_name:
            messagebox.showerror("Error", "Search name cannot be empty.")
            return

        center_info = get_center_info_by_name(search_name)

        if center_info:
            display_window = tk.Toplevel(self.root)
            display_window.title(f"Search Result: {search_name}")
            display_window.geometry("400x300")
            text_area = scrolledtext.ScrolledText(display_window, wrap=tk.WORD, width=50, height=15)
            text_area.pack(padx=10, pady=10, fill="both", expand=True)
            text_area.insert(tk.INSERT, center_info)
            text_area.config(state=tk.DISABLED)
            tk.Button(display_window, text="Close", command=display_window.destroy).pack(pady=5)
        else:
            messagebox.showinfo("Not Found", f"No vaccination center found with the name '{search_name}'.")


    def list_registered_users(self):
        content = read_file_content(USER_INFO_FILE)
        if not content.strip():
             display_text = "No users registered yet."
        else:
            # Filter lines like original code
            lines = content.splitlines()
            filtered_lines = [line for line in lines if "User ID" in line or \
                              "Full Name" in line or \
                              "Phone Number" in line or \
                              "National ID" in line or \
                              "Email" in line or \
                              "Reserve Vaccination" in line or \
                              line.strip().startswith("_")]
            display_text = "\n".join(filtered_lines)
            if not display_text.strip():
                 display_text = "No users registered yet."

        display_window = tk.Toplevel(self.root)
        display_window.title("Registered Users")
        display_window.geometry("600x500")
        text_area = scrolledtext.ScrolledText(display_window, wrap=tk.WORD, width=70, height=25)
        text_area.pack(padx=10, pady=10, fill="both", expand=True)
        text_area.insert(tk.INSERT, display_text)
        text_area.config(state=tk.DISABLED)
        tk.Button(display_window, text="Close", command=display_window.destroy).pack(pady=5)


    def add_reservation_date(self):
        user_id = simpledialog.askstring("Add Reservation Date", "Enter User ID:", parent=self.root)
        if not user_id or not user_id.isdigit():
            messagebox.showerror("Error", "Invalid User ID.")
            return

        # Check if user ID exists in the reservation file structure
        reservation_data = read_file_content(USER_RESERVATION_FILE)
        if f"User ID: {user_id}\n" not in reservation_data:
             # Check if user exists in main info file to give better error
             if check_id_exists(user_id, USER_INFO_FILE):
                  messagebox.showerror("Error", f"User ID {user_id} found, but no base reservation record exists. Cannot add date.")
             else:
                  messagebox.showerror("Error", f"User ID {user_id} does not exist.")
             return

        # Get date components
        day = simpledialog.askstring("Input", "Enter Day (DD):", parent=self.root)
        month = simpledialog.askstring("Input", "Enter Month (MM):", parent=self.root)
        year = simpledialog.askstring("Input", "Enter Year (YYYY):", parent=self.root)

        if not (day and day.isdigit() and month and month.isdigit() and year and year.isdigit()):
            messagebox.showerror("Error", "Invalid date components. Please enter numbers.", parent=self.root)
            return

        try:
            day_i, month_i, year_i = int(day), int(month), int(year)
            # Basic date validation
            if not (1 <= month_i <= 12 and 1 <= day_i <= 31 and year_i > 2000): # Simple checks
                 raise ValueError("Invalid date range")
            reservation_date_str = f"Your Reservation Date: ({day_i:02d}-{month_i:02d}-{year_i})"
        except ValueError:
             messagebox.showerror("Error", "Invalid date values.", parent=self.root)
             return

        # Update the reservation file
        lines = reservation_data.splitlines()
        updated_lines = []
        found = False
        added = False # Flag to prevent adding multiple times if ID appears more than once

        for i, line in enumerate(lines):
            updated_lines.append(line) # Add current line first
            if f"User ID: {user_id}" in line and not added:
                found = True
                # Check if date already exists, if so, maybe update or warn?
                # Original code just adds the line after the ID line.
                # Let's check if the *next* line is already a date to avoid duplicates.
                if i + 1 < len(lines) and "Your Reservation Date:" in lines[i+1]:
                     # Replace existing date line
                     updated_lines.pop() # Remove the old date line we just added
                     updated_lines.append(reservation_date_str) # Add the new one
                else:
                     # Insert the new date line
                     updated_lines.append(reservation_date_str)
                added = True # Mark as added

        if found:
            write_file_content(USER_RESERVATION_FILE, "\n".join(updated_lines) + "\n")
            messagebox.showinfo("Success", f"Reservation date added/updated for User ID {user_id}.", parent=self.root)
        else:
            # This case should have been caught earlier, but double-check
            messagebox.showerror("Error", f"User ID {user_id} not found in reservation file.", parent=self.root)


    # --- Logout ---
    def logout(self):
        self.logged_in_user_email = None
        self.logged_in_user_id = None
        self.logged_in_admin_email = None
        messagebox.showinfo("Logout", "You have been logged out.")
        self.show_initial_screen()


# --- Main Execution ---
if __name__ == "__main__":
    root = tk.Tk()
    app = VaccinationApp(root)
    root.mainloop()

