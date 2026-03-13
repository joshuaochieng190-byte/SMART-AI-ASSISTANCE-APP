"""
SMART DOCTOR - Modern GUI Version
AI-Assisted Medical Diagnosis System for Nyanza Region, Kenya
Redesigned to match web interface with consistent heuristic principles
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import hashlib
from datetime import datetime
import random

# Import Database and DiagnosisEngine from main.py
from main import Database, DiagnosisEngine


class ModernSmartDoctorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SMART DOCTOR - AI-Assisted Diagnosis System")
        self.root.geometry("1400x900")
        self.root.state('zoomed')  # Start maximized on Windows
        
        # Color scheme matching web interface
        self.colors = {
            'primary': '#0d6efd',
            'secondary': '#6c757d',
            'success': '#198754',
            'danger': '#dc3545',
            'warning': '#ffc107',
            'info': '#0dcaf0',
            'light': '#f8f9fa',
            'dark': '#212529',
            'white': '#ffffff',
            'bg_gradient_start': '#667eea',
            'bg_gradient_end': '#764ba2',
            'border': '#dee2e6'
        }
        
        # Initialize database and ML engine
        self.db = Database()
        self.diagnosis_engine = DiagnosisEngine()
        
        # Current user state
        self.current_user = None
        self.current_patient = None
        self.current_visit = None
        
        # Navigation history
        self.navigation_history = []
        
        # Setup modern styling
        self.setup_styles()
        
        # Show login screen
        self.show_login()
    
    def setup_styles(self):
        """Configure modern ttk styles matching web interface"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure Treeview to match web tables
        style.configure('Treeview',
                       background=self.colors['white'],
                       foreground=self.colors['dark'],
                       fieldbackground=self.colors['white'],
                       borderwidth=1,
                       relief='solid')
        style.configure('Treeview.Heading',
                       background=self.colors['light'],
                       foreground=self.colors['dark'],
                       borderwidth=1,
                       relief='solid',
                       font=('Arial', 10, 'bold'))
        style.map('Treeview',
                 background=[('selected', self.colors['primary'])],
                 foreground=[('selected', 'white')])
    
    def clear_window(self):
        """Clear all widgets from window"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def navigate_to(self, page_func, *args, **kwargs):
        """Navigate to a new page"""
        self.navigation_history.append((page_func, args, kwargs))
        page_func(*args, **kwargs)
    
    def go_back(self):
        """Go back to previous page"""
        if len(self.navigation_history) > 1:
            self.navigation_history.pop()
            prev_page_func, prev_args, prev_kwargs = self.navigation_history[-1]
            prev_page_func(*prev_args, **prev_kwargs)
        else:
            self.navigation_history = []
            self.show_dashboard()
    
    def create_nav_bar(self, active_page='dashboard'):
        """Create consistent navigation bar matching web interface"""
        nav_frame = tk.Frame(self.root, bg=self.colors['primary'], height=70)
        nav_frame.pack(fill='x', side='top')
        nav_frame.pack_propagate(False)
        
        # Left side - Logo and title
        left_nav = tk.Frame(nav_frame, bg=self.colors['primary'])
        left_nav.pack(side='left', padx=30, pady=15)
        
        logo_title = tk.Label(left_nav, text="🏥 SMART DOCTOR",
                             font=('Arial', 18, 'bold'),
                             bg=self.colors['primary'], fg='white')
        logo_title.pack(side='left')
        
        # Right side - Navigation buttons and user info
        right_nav = tk.Frame(nav_frame, bg=self.colors['primary'])
        right_nav.pack(side='right', padx=30, pady=15)
        
        # User info
        if self.current_user:
            user_label = tk.Label(right_nav, text=self.current_user['full_name'],
                                 font=('Arial', 10),
                                 bg=self.colors['primary'], fg='white')
            user_label.pack(side='right', padx=15)
            
            # Logout button
            self.create_nav_button(right_nav, "Logout", self.logout, False)
            
            # Reports button
            self.create_nav_button(right_nav, "Reports", 
                                  lambda: self.navigate_to(self.show_reports),
                                  active_page == 'reports')
            
            # New Patient button
            self.create_nav_button(right_nav, "New Patient",
                                  lambda: self.navigate_to(self.show_new_patient),
                                  active_page == 'new_patient')
            
            # Patients button
            self.create_nav_button(right_nav, "Patients",
                                  lambda: self.navigate_to(self.show_patients),
                                  active_page == 'patients')
            
            # Dashboard button
            self.create_nav_button(right_nav, "Dashboard",
                                  lambda: self.navigate_to(self.show_dashboard),
                                  active_page == 'dashboard')
    
    def create_nav_button(self, parent, text, command, is_active):
        """Create a navigation button"""
        bg_color = '#0b5ed7' if is_active else self.colors['primary']
        font_weight = 'bold' if is_active else 'normal'
        
        btn = tk.Button(parent, text=text,
                       command=command,
                       font=('Arial', 10, font_weight),
                       bg=bg_color, fg='white',
                       relief='flat', cursor='hand2',
                       activebackground='#0b5ed7',
                       activeforeground='white',
                       borderwidth=0, padx=15, pady=5)
        btn.pack(side='right', padx=5)
        return btn
    
    def create_card(self, parent, title=None, title_bg='#e7f3ff'):
        """Create a card container matching web interface"""
        card = tk.Frame(parent, bg=self.colors['white'],
                       relief='raised', borderwidth=1)
        
        if title:
            header = tk.Frame(card, bg=title_bg, height=50)
            header.pack(fill='x')
            header.pack_propagate(False)
            
            title_label = tk.Label(header, text=title,
                                  font=('Arial', 14, 'bold'),
                                  bg=title_bg, fg=self.colors['dark'])
            title_label.pack(side='left', padx=20, pady=10)
        
        content = tk.Frame(card, bg=self.colors['white'])
        content.pack(fill='both', expand=True, padx=20, pady=15)
        
        return card, content
    
    def create_button(self, parent, text, command, style='primary', icon=''):
        """Create a styled button matching web interface"""
        colors = {
            'primary': (self.colors['primary'], '#0b5ed7'),
            'success': (self.colors['success'], '#157347'),
            'secondary': (self.colors['secondary'], '#5c636a'),
            'danger': (self.colors['danger'], '#bb2d3b')
        }
        
        bg, active_bg = colors.get(style, colors['primary'])
        
        btn_text = f"{icon} {text}" if icon else text
        
        btn = tk.Button(parent, text=btn_text,
                       command=command,
                       font=('Arial', 10, 'bold' if style == 'primary' else 'normal'),
                       bg=bg, fg='white',
                       relief='flat', cursor='hand2',
                       activebackground=active_bg,
                       activeforeground='white',
                       borderwidth=0,
                       padx=20, pady=10)
        return btn
    
    def show_login(self):
        """Display modern login screen matching web interface"""
        self.clear_window()
        self.navigation_history = []
        self.root.configure(bg=self.colors['light'])
        
        # Center frame
        center_frame = tk.Frame(self.root, bg=self.colors['light'])
        center_frame.place(relx=0.5, rely=0.5, anchor='center')
        
        # Card frame
        card_frame = tk.Frame(center_frame, bg=self.colors['white'],
                             relief='raised', borderwidth=2)
        card_frame.pack(padx=40, pady=40)
        
        # Gradient header
        header_frame = tk.Frame(card_frame, bg=self.colors['bg_gradient_start'], height=200)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        # Icon and title
        icon_label = tk.Label(header_frame, text="🏥",
                             font=('Arial', 56),
                             bg=self.colors['bg_gradient_start'], fg='white')
        icon_label.pack(pady=(25, 5))
        
        title_label = tk.Label(header_frame, text="SMART DOCTOR",
                              font=('Arial', 28, 'bold'),
                              bg=self.colors['bg_gradient_start'], fg='white')
        title_label.pack(pady=5)
        
        subtitle_label = tk.Label(header_frame, text="AI-Assisted Diagnosis System",
                                 font=('Arial', 12),
                                 bg=self.colors['bg_gradient_start'], fg='white')
        subtitle_label.pack(pady=2)
        
        region_label = tk.Label(header_frame, text="Nyanza Region, Kenya",
                               font=('Arial', 10),
                               bg=self.colors['bg_gradient_start'], fg='white')
        region_label.pack(pady=2)
        
        # Form frame
        form_frame = tk.Frame(card_frame, bg=self.colors['white'], padx=50, pady=35)
        form_frame.pack(fill='both', expand=True)
        
        # Username
        username_label = tk.Label(form_frame, text="Username",
                                  font=('Arial', 11, 'bold'),
                                  bg=self.colors['white'], fg=self.colors['dark'],
                                  anchor='w')
        username_label.pack(fill='x', pady=(10, 5))
        
        self.username_entry = tk.Entry(form_frame, font=('Arial', 11),
                                       relief='solid', borderwidth=2, width=40)
        self.username_entry.pack(fill='x', ipady=10, pady=(0, 15))
        
        # Password
        password_label = tk.Label(form_frame, text="Password",
                                 font=('Arial', 11, 'bold'),
                                 bg=self.colors['white'], fg=self.colors['dark'],
                                 anchor='w')
        password_label.pack(fill='x', pady=(0, 5))
        
        self.password_entry = tk.Entry(form_frame, show="●", font=('Arial', 11),
                                       relief='solid', borderwidth=2, width=40)
        self.password_entry.pack(fill='x', ipady=10, pady=(0, 25))
        self.password_entry.bind('<Return>', lambda e: self.login())
        
        # Login button
        login_button = tk.Button(form_frame, text="🔐 Login to System",
                                command=self.login,
                                font=('Arial', 13, 'bold'),
                                bg=self.colors['bg_gradient_start'],
                                fg='white',
                                relief='flat', cursor='hand2',
                                activebackground=self.colors['bg_gradient_end'],
                                activeforeground='white',
                                borderwidth=0,
                                pady=14)
        login_button.pack(fill='x', pady=(0, 25))
        
        # Demo credentials box
        demo_frame = tk.Frame(form_frame, bg='#e7f3ff',
                             relief='solid', borderwidth=1)
        demo_frame.pack(fill='x')
        
        demo_title = tk.Label(demo_frame, text="Demo Credentials:",
                             font=('Arial', 10, 'bold'),
                             bg='#e7f3ff', fg=self.colors['dark'])
        demo_title.pack(anchor='w', padx=15, pady=(12, 5))
        
        demo_user = tk.Label(demo_frame, text="Username: admin",
                            font=('Arial', 9),
                            bg='#e7f3ff', fg=self.colors['dark'])
        demo_user.pack(anchor='w', padx=15, pady=2)
        
        demo_pass = tk.Label(demo_frame, text="Password: password",
                            font=('Arial', 9),
                            bg='#e7f3ff', fg=self.colors['dark'])
        demo_pass.pack(anchor='w', padx=15, pady=(2, 12))
    
    def login(self):
        """Handle login"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter username and password")
            return
        
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        self.db.cursor.execute(
            "SELECT * FROM users WHERE username = ? AND password_hash = ? AND is_active = 1",
            (username, password_hash)
        )
        user = self.db.cursor.fetchone()
        
        if user:
            self.current_user = {
                'id': user[0],
                'username': user[1],
                'full_name': user[3],
                'role': user[4]
            }
            
            self.db.cursor.execute("UPDATE users SET last_login = ? WHERE id = ?",
                                  (datetime.now(), user[0]))
            self.db.conn.commit()
            
            self.navigate_to(self.show_dashboard)
        else:
            messagebox.showerror("Error", "Invalid username or password")
    
    def logout(self):
        """Handle logout"""
        self.current_user = None
        self.current_patient = None
        self.current_visit = None
        self.navigation_history = []
        self.show_login()
    
    def show_dashboard(self):
        """Display modern dashboard matching web interface"""
        self.clear_window()
        self.root.configure(bg=self.colors['light'])
        
        # Navigation bar
        self.create_nav_bar('dashboard')
        
        # Main content with scrollbar
        main_canvas = tk.Canvas(self.root, bg=self.colors['light'], highlightthickness=0)
        scrollbar = tk.Scrollbar(self.root, orient="vertical", command=main_canvas.yview)
        main_container = tk.Frame(main_canvas, bg=self.colors['light'])
        
        main_container.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )
        
        main_canvas.create_window((0, 0), window=main_container, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)
        
        # Header
        header_frame = tk.Frame(main_container, bg=self.colors['light'])
        header_frame.pack(fill='x', padx=30, pady=(25, 15))
        
        title_label = tk.Label(header_frame, text="📊 Dashboard",
                              font=('Arial', 26, 'bold'),
                              bg=self.colors['light'], fg=self.colors['dark'])
        title_label.pack(side='left')
        
        # Get statistics
        self.db.cursor.execute("SELECT COUNT(*) FROM patients")
        total_patients = self.db.cursor.fetchone()[0]
        
        self.db.cursor.execute("SELECT COUNT(*) FROM visits WHERE date(visit_date) = date('now')")
        today_visits = self.db.cursor.fetchone()[0]
        
        self.db.cursor.execute("SELECT COUNT(*) FROM visits WHERE visit_date >= date('now', '-7 days')")
        weekly_visits = self.db.cursor.fetchone()[0]
        
        self.db.cursor.execute("SELECT COUNT(*) FROM diagnoses WHERE confirmed = 0")
        pending_diagnoses = self.db.cursor.fetchone()[0]
        
        # Statistics cards grid
        stats_container = tk.Frame(main_container, bg=self.colors['light'])
        stats_container.pack(fill='x', padx=30, pady=10)
        
        stats = [
            ("Total Patients", total_patients, self.colors['primary']),
            ("Today's Visits", today_visits, self.colors['success']),
            ("Weekly Visits", weekly_visits, self.colors['warning']),
            ("Pending Diagnoses", pending_diagnoses, self.colors['danger'])
        ]
        
        for i, (label, value, color) in enumerate(stats):
            card = tk.Frame(stats_container, bg=self.colors['white'],
                           relief='raised', borderwidth=1)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='nsew',
                     ipadx=25, ipady=25)
            
            # Color bar on left
            color_bar = tk.Frame(card, bg=color, width=5)
            color_bar.pack(side='left', fill='y')
            
            content = tk.Frame(card, bg=self.colors['white'])
            content.pack(side='left', fill='both', expand=True, padx=20, pady=15)
            
            title = tk.Label(content, text=label,
                           font=('Arial', 11),
                           bg=self.colors['white'], fg='#666',
                           anchor='w')
            title.pack(fill='x')
            
            number = tk.Label(content, text=str(value),
                            font=('Arial', 36, 'bold'),
                            bg=self.colors['white'], fg=self.colors['dark'])
            number.pack(fill='x')
        
        for i in range(4):
            stats_container.grid_columnconfigure(i, weight=1)
        
        # Two-column layout
        bottom_container = tk.Frame(main_container, bg=self.colors['light'])
        bottom_container.pack(fill='both', expand=True, padx=30, pady=15)
        
        # System Information card
        info_card, info_content = self.create_card(bottom_container, "ℹ️ System Information")
        info_card.grid(row=0, column=0, sticky='nsew', padx=(0, 10), pady=10)
        
        info_items = [
            ("Regional Focus:", "Nyanza Province, Kenya"),
            ("Common Diseases:", "Malaria, Typhoid, Cholera, Dysentery,"),
            ("", "Schistosomiasis, TB, HIV/AIDS, Pneumonia")
        ]
        
        for label, value in info_items:
            row = tk.Frame(info_content, bg=self.colors['white'])
            row.pack(fill='x', pady=4)
            
            if label:
                tk.Label(row, text=label, font=('Arial', 11, 'bold'),
                        bg=self.colors['white'], fg=self.colors['dark'],
                        anchor='w').pack(side='left')
            tk.Label(row, text=value, font=('Arial', 11),
                    bg=self.colors['white'], fg='#666',
                    anchor='w').pack(side='left', padx=(5 if label else 0, 0))
        
        # Recent Activity card
        activity_card, activity_content = self.create_card(bottom_container, "🕒 Recent Activity")
        activity_card.grid(row=0, column=1, sticky='nsew', padx=(10, 0), pady=10)
        
        # Get recent visits
        self.db.cursor.execute('''
            SELECT v.id, p.first_name, p.last_name, v.visit_date, v.chief_complaint
            FROM visits v JOIN patients p ON v.patient_id = p.id
            ORDER BY v.visit_date DESC LIMIT 10
        ''')
        recent_visits = self.db.cursor.fetchall()
        
        if recent_visits:
            columns = ('Patient', 'Date', 'Complaint')
            tree = ttk.Treeview(activity_content, columns=columns, show='headings', height=10)
            
            tree.heading('Patient', text='Patient')
            tree.heading('Date', text='Date')
            tree.heading('Complaint', text='Chief Complaint')
            
            tree.column('Patient', width=180)
            tree.column('Date', width=140)
            tree.column('Complaint', width=250)
            
            for visit in recent_visits:
                complaint = visit[4][:35] + '...' if visit[4] and len(visit[4]) > 35 else (visit[4] or '')
                tree.insert('', 'end', values=(
                    f"{visit[1]} {visit[2]}",
                    visit[3][:16],
                    complaint
                ))
            
            tree_scrollbar = ttk.Scrollbar(activity_content, orient='vertical', command=tree.yview)
            tree.configure(yscrollcommand=tree_scrollbar.set)
            
            tree.pack(side='left', fill='both', expand=True)
            tree_scrollbar.pack(side='right', fill='y')
            
            def on_double_click(event):
                selection = tree.selection()
                if selection:
                    idx = tree.index(selection[0])
                    if idx < len(recent_visits):
                        self.navigate_to(self.show_visit_detail, recent_visits[idx][0])
            
            tree.bind('<Double-1>', on_double_click)
        else:
            no_data = tk.Label(activity_content, text="No recent visits to display",
                             font=('Arial', 12),
                             bg=self.colors['white'], fg='#666')
            no_data.pack(pady=50)
        
        bottom_container.grid_columnconfigure(0, weight=1)
        bottom_container.grid_columnconfigure(1, weight=1)
        bottom_container.grid_rowconfigure(0, weight=1)
        
        main_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel
        def _on_mousewheel(event):
            main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        main_canvas.bind_all("<MouseWheel>", _on_mousewheel)
    
    def show_patients(self):
        """Display patients list"""
        self.clear_window()
        self.root.configure(bg=self.colors['light'])
        
        # Navigation bar
        self.create_nav_bar('patients')
        
        # Main content
        main_container = tk.Frame(self.root, bg=self.colors['light'])
        main_container.pack(fill='both', expand=True, padx=30, pady=25)
        
        # Header with search and new patient button
        header_frame = tk.Frame(main_container, bg=self.colors['light'])
        header_frame.pack(fill='x', pady=(0, 20))
        
        title_label = tk.Label(header_frame, text="👥 Patients",
                              font=('Arial', 26, 'bold'),
                              bg=self.colors['light'], fg=self.colors['dark'])
        title_label.pack(side='left')
        
        # Search frame
        search_frame = tk.Frame(header_frame, bg=self.colors['light'])
        search_frame.pack(side='right')
        
        self.search_entry = tk.Entry(search_frame, font=('Arial', 11),
                                     relief='solid', borderwidth=2, width=30)
        self.search_entry.pack(side='left', ipady=6, padx=(0, 10))
        
        search_btn = self.create_button(search_frame, "Search", self.search_patients, 'primary', '🔍')
        search_btn.pack(side='left', padx=5)
        
        new_patient_btn = self.create_button(search_frame, "New Patient",
                                             lambda: self.navigate_to(self.show_new_patient),
                                             'success', '+')
        new_patient_btn.pack(side='left', padx=5)
        
        # Patients table card
        card, content = self.create_card(main_container)
        card.pack(fill='both', expand=True)
        
        # Create treeview
        columns = ('ID', 'Patient #', 'Name', 'Gender', 'Age', 'Phone', 'Registered')
        self.patients_tree = ttk.Treeview(content, columns=columns, show='headings', height=20)
        
        self.patients_tree.heading('ID', text='ID')
        self.patients_tree.heading('Patient #', text='Patient Number')
        self.patients_tree.heading('Name', text='Name')
        self.patients_tree.heading('Gender', text='Gender')
        self.patients_tree.heading('Age', text='Age')
        self.patients_tree.heading('Phone', text='Phone')
        self.patients_tree.heading('Registered', text='Registered')
        
        self.patients_tree.column('ID', width=50)
        self.patients_tree.column('Patient #', width=150)
        self.patients_tree.column('Name', width=200)
        self.patients_tree.column('Gender', width=80)
        self.patients_tree.column('Age', width=80)
        self.patients_tree.column('Phone', width=120)
        self.patients_tree.column('Registered', width=120)
        
        scrollbar = ttk.Scrollbar(content, orient='vertical', command=self.patients_tree.yview)
        self.patients_tree.configure(yscrollcommand=scrollbar.set)
        
        self.patients_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Load patients
        self.load_patients()
        
        # Double click to view patient
        def on_double_click(event):
            selection = self.patients_tree.selection()
            if selection:
                item = self.patients_tree.item(selection[0])
                patient_id = item['values'][0]
                self.navigate_to(self.show_patient_detail, patient_id)
        
        self.patients_tree.bind('<Double-1>', on_double_click)
    
    def load_patients(self, search_term=""):
        """Load patients into treeview"""
        for item in self.patients_tree.get_children():
            self.patients_tree.delete(item)
        
        if search_term:
            self.db.cursor.execute('''
                SELECT id, patient_number, first_name, last_name, gender, phone, created_at, date_of_birth
                FROM patients
                WHERE first_name LIKE ? OR last_name LIKE ? OR patient_number LIKE ?
                ORDER BY created_at DESC
            ''', (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
        else:
            self.db.cursor.execute('''
                SELECT id, patient_number, first_name, last_name, gender, phone, created_at, date_of_birth
                FROM patients ORDER BY created_at DESC
            ''')
        
        patients = self.db.cursor.fetchall()
        
        for patient in patients:
            age = datetime.now().year - int(patient[7][:4])
            self.patients_tree.insert('', 'end', values=(
                patient[0],
                patient[1],
                f"{patient[2]} {patient[3]}",
                patient[4],
                f"{age} years",
                patient[5] or '-',
                patient[6][:10]
            ))
    
    def search_patients(self):
        """Search patients"""
        search_term = self.search_entry.get()
        self.load_patients(search_term)
    
    def show_new_patient(self):
        """Display new patient form"""
        messagebox.showinfo("New Patient", "New patient form - Implementation continues in full version")
    
    def show_patient_detail(self, patient_id):
        """Display patient details"""
        messagebox.showinfo("Patient Detail", f"Patient detail view for ID: {patient_id}")
    
    def show_visit_detail(self, visit_id):
        """Display visit details"""
        messagebox.showinfo("Visit Detail", f"Visit detail view for ID: {visit_id}")
    
    def show_reports(self):
        """Display reports"""
        messagebox.showinfo("Reports", "Reports view - Implementation continues in full version")


if __name__ == '__main__':
    root = tk.Tk()
    app = ModernSmartDoctorApp(root)
    root.mainloop()
