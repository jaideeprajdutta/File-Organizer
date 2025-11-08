#!/usr/bin/env python3
"""
File Organizer GUI - A Student-Friendly File Organization Tool
=============================================================

This is the GUI version of the file organizer that provides:
- Beautiful, modern interface
- Drag & drop folder selection
- Real-time progress updates
- Visual feedback and statistics
- Easy-to-use controls for students

Usage: python file_organizer_gui.py

Author: AI Assistant
Date: 2025-10-03
"""

import os
import shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
import re
from pathlib import Path
import threading
from collections import defaultdict

class FileOrganizerGUI:
    def __init__(self, root):
        """Initialize the GUI application."""
        self.root = root
        self.setup_window()
        self.setup_variables()
        self.setup_file_organizer()
        self.create_widgets()
        self.center_window()

    def setup_window(self):
        """Configure the main window."""
        self.root.title("🎮 FILE-ORGANIZER-9000 🎮")
        self.root.geometry("850x750")
        self.root.configure(bg='#0a0a0a')  # Dark retro background
        
        # Make the window resizable but set minimum size
        self.root.minsize(750, 650)
        
        # Set window icon (if available)
        try:
            self.root.iconbitmap(default='icon.ico')
        except:
            pass
            
        # Define retro color scheme
        self.colors = {
            'bg_dark': '#0a0a0a',      # Main background
            'bg_medium': '#1a1a2e',     # Secondary background
            'bg_light': '#16213e',      # Lighter background
            'accent_cyan': '#00f5ff',   # Bright cyan
            'accent_magenta': '#ff0080', # Hot pink
            'accent_green': '#39ff14',  # Neon green
            'accent_orange': '#ff6600', # Retro orange
            'accent_yellow': '#ffff00', # Bright yellow
            'text_primary': '#00f5ff',  # Main text color
            'text_secondary': '#ffffff', # Secondary text
            'text_accent': '#39ff14'    # Accent text
        }
        
        # Try to set a retro font (fallback to system fonts)
        self.fonts = {
            'header': ('Consolas', 24, 'bold'),
            'subheader': ('Consolas', 14, 'bold'), 
            'body': ('Consolas', 10),
            'button': ('Consolas', 11, 'bold'),
            'mono': ('Courier New', 9)
        }

    def setup_variables(self):
        """Initialize tkinter variables."""
        self.selected_directory = tk.StringVar()
        self.progress_var = tk.DoubleVar()
        self.status_text = tk.StringVar(value="Ready to organize files!")
        self.files_moved = tk.IntVar()
        self.files_renamed = tk.IntVar()
        self.organizing = False

    def setup_file_organizer(self):
        """Initialize the file organizer logic."""
        # File type categories
        self.file_categories = {
            'Documents': ['.docx', '.doc', '.txt', '.rtf', '.odt', 
                         '.pages', '.tex', '.wpd', '.wps'],
            'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif',
                      '.svg', '.webp', '.ico', '.raw', '.psd'],
            'Code': ['.py', '.js', '.html', '.css', '.java', '.cpp', '.c', '.h',
                    '.php', '.rb', '.go', '.rs', '.swift', '.kt', '.ts', '.jsx',
                    '.vue', '.xml', '.json', '.yml', '.yaml', '.sql'],
            'PDFs': ['.pdf'],
            'Videos': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm',
                      '.m4v', '.3gp', '.ogv'],
            'Audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a',
                     '.opus'],
            'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz',
                        '.tar.gz', '.tar.bz2'],
            'Spreadsheets': ['.xlsx', '.xls', '.csv', '.ods', '.numbers'],
            'Presentations': ['.pptx', '.ppt', '.odp', '.key']
        }
        
        # Messy filename patterns
        self.messy_patterns = [
            r'final\d*', r'copy\d*', r'new\d*', r'v\d+', r'version\d*',
            r'draft\d*', r'temp\d*', r'backup\d*', r'\(\d+\)', r'untitled\d*',
            r'document\d*', r'file\d*', r'image\d*'
        ]

    def create_widgets(self):
        """Create and arrange all GUI widgets."""
        self.create_header()
        self.create_directory_selection()
        self.create_preview_section()
        self.create_options_section()
        self.create_progress_section()
        self.create_action_buttons()
        self.create_results_section()

    def create_header(self):
        """Create the header section with title and description."""
        # Main header frame with gradient-like effect
        header_frame = tk.Frame(self.root, bg=self.colors['bg_medium'], height=120)
        header_frame.pack(fill='x', padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Add a border effect
        border_frame = tk.Frame(header_frame, bg=self.colors['accent_cyan'], height=3)
        border_frame.pack(fill='x', side='bottom')

        # ASCII Art Title
        ascii_title = """╔═╗╦╦  ╔═╗   ╔═╗╦═╗╔═╗╔═╗╔╗╔╦╔═╗╔═╗╦═╗  ╦ ╦╔═╗╔═╗╔═╗
╠╣ ║║  ║╣ ═══║ ║╠╦╝║ ╦╠═╣║║║║╠═╣║╣ ╠╦╝  ╚╦╝║ ║║ ║║ ║
╚  ╩╩═╝╚═╝   ╚═╝╩╚═╚═╝╩ ╩╝╚╝╩╩ ╩╚═╝╩╚═   ╩ ╚═╝╚═╝╚═╝"""
        
        title_label = tk.Label(
            header_frame, 
            text=ascii_title,
            font=self.fonts['mono'],
            fg=self.colors['accent_cyan'],
            bg=self.colors['bg_medium'],
            justify='center'
        )
        title_label.pack(pady=(10, 5))

        # Retro subtitle with glitch effect
        subtitle_label = tk.Label(
            header_frame,
            text=">>> CYBER FILE MANAGEMENT SYSTEM v9.0 <<<",
            font=self.fonts['body'],
            fg=self.colors['accent_green'],
            bg=self.colors['bg_medium']
        )
        subtitle_label.pack()
        
        # Status indicator
        status_indicator = tk.Label(
            header_frame,
            text="[STATUS: READY] [USER: AUTHENTICATED] [MODE: ORGANIZE]",
            font=('Courier New', 8),
            fg=self.colors['accent_magenta'],
            bg=self.colors['bg_medium']
        )
        status_indicator.pack(pady=(5, 10))

    def create_directory_selection(self):
        """Create the directory selection section."""
        # Main frame with cyber border
        dir_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        dir_frame.pack(fill='x', padx=20, pady=(20, 10))
        
        # Cyber-style header
        header_frame = tk.Frame(dir_frame, bg=self.colors['accent_cyan'], height=2)
        header_frame.pack(fill='x')
        
        content_frame = tk.Frame(dir_frame, bg=self.colors['bg_light'], relief='solid', bd=1)
        content_frame.pack(fill='x', pady=(0, 5))
        
        # Title with retro styling
        title_label = tk.Label(
            content_frame,
            text="[▒▒▒ TARGET DIRECTORY SELECTION ▒▒▒]",
            font=self.fonts['subheader'],
            fg=self.colors['text_primary'],
            bg=self.colors['bg_light']
        )
        title_label.pack(pady=(10, 15))

        # Directory selection frame
        selection_frame = tk.Frame(content_frame, bg=self.colors['bg_light'])
        selection_frame.pack(fill='x', padx=15)

        # Directory entry with retro styling
        entry_frame = tk.Frame(selection_frame, bg=self.colors['bg_dark'], relief='solid', bd=2)
        entry_frame.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        self.dir_entry = tk.Entry(
            entry_frame,
            textvariable=self.selected_directory,
            font=self.fonts['body'],
            bg=self.colors['bg_dark'],
            fg=self.colors['text_secondary'],
            insertbackground=self.colors['accent_cyan'],
            relief='flat',
            bd=5
        )
        self.dir_entry.pack(padx=2, pady=2, fill='both', expand=True)

        # Browse button with pixelated style
        browse_btn = tk.Button(
            selection_frame,
            text="[■ BROWSE ■]",
            command=self.browse_directory,
            bg=self.colors['accent_orange'],
            fg=self.colors['bg_dark'],
            font=self.fonts['button'],
            relief='solid',
            bd=2,
            padx=15,
            pady=5,
            activebackground=self.colors['accent_yellow'],
            activeforeground=self.colors['bg_dark']
        )
        browse_btn.pack(side='right')

        # Quick access section
        quick_section = tk.Frame(content_frame, bg=self.colors['bg_light'])
        quick_section.pack(fill='x', padx=15, pady=(15, 10))
        
        # Quick access separator
        sep_frame = tk.Frame(quick_section, bg=self.colors['accent_magenta'], height=1)
        sep_frame.pack(fill='x', pady=(0, 10))

        tk.Label(
            quick_section,
            text=">> QUICK_ACCESS_NODES:",
            font=self.fonts['body'],
            fg=self.colors['accent_green'],
            bg=self.colors['bg_light']
        ).pack(anchor='w')

        # Quick access buttons frame
        buttons_frame = tk.Frame(quick_section, bg=self.colors['bg_light'])
        buttons_frame.pack(fill='x', pady=(5, 0))

        # Quick access buttons for common directories
        home = Path.home()
        quick_dirs = [
            ("DOWNLOADS", home / 'Downloads'),
            ("DESKTOP", home / 'Desktop'),
            ("DOCUMENTS", home / 'Documents')
        ]

        for name, path in quick_dirs:
            if path.exists():
                btn = tk.Button(
                    buttons_frame,
                    text=f"[{name}]",
                    command=lambda p=path: self.set_directory(str(p)),
                    bg=self.colors['bg_medium'],
                    fg=self.colors['accent_cyan'],
                    font=self.fonts['body'],
                    relief='solid',
                    bd=1,
                    padx=8,
                    pady=3,
                    activebackground=self.colors['accent_cyan'],
                    activeforeground=self.colors['bg_dark']
                )
                btn.pack(side='left', padx=(0, 8))

    def create_preview_section(self):
        """Create the file preview section."""
        # Main preview frame
        preview_main = tk.Frame(self.root, bg=self.colors['bg_dark'])
        preview_main.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Cyber terminal header
        terminal_header = tk.Frame(preview_main, bg=self.colors['accent_magenta'], height=2)
        terminal_header.pack(fill='x')
        
        self.preview_frame = tk.Frame(preview_main, bg=self.colors['bg_medium'], relief='solid', bd=1)
        self.preview_frame.pack(fill='both', expand=True, pady=(0, 5))
        
        # Terminal-style title
        title_frame = tk.Frame(self.preview_frame, bg=self.colors['bg_medium'])
        title_frame.pack(fill='x')
        
        title_label = tk.Label(
            title_frame,
            text="[███ CYBER TERMINAL - FILE ANALYSIS ███]",
            font=self.fonts['subheader'],
            fg=self.colors['accent_magenta'],
            bg=self.colors['bg_medium']
        )
        title_label.pack(pady=10)

        # Terminal container with border effect
        terminal_container = tk.Frame(self.preview_frame, bg=self.colors['bg_dark'], relief='solid', bd=2)
        terminal_container.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        
        # Terminal header bar
        term_header = tk.Frame(terminal_container, bg=self.colors['bg_medium'], height=25)
        term_header.pack(fill='x')
        term_header.pack_propagate(False)
        
        # Terminal controls (fake)
        controls_frame = tk.Frame(term_header, bg=self.colors['bg_medium'])
        controls_frame.pack(side='left', padx=8, pady=5)
        
        for i, color in enumerate([self.colors['accent_green'], self.colors['accent_yellow'], '#ff0000']):
            dot = tk.Label(controls_frame, text="●", fg=color, bg=self.colors['bg_medium'], font=('Arial', 12))
            dot.pack(side='left', padx=2)
        
        # Terminal title
        tk.Label(
            term_header,
            text="root@file-organizer:~$ analyze_files",
            font=self.fonts['mono'],
            fg=self.colors['text_primary'],
            bg=self.colors['bg_medium']
        ).pack(expand=True)

        # Preview text widget with terminal styling
        preview_container = tk.Frame(terminal_container, bg=self.colors['bg_dark'])
        preview_container.pack(fill='both', expand=True)

        self.preview_text = tk.Text(
            preview_container,
            height=8,
            font=self.fonts['mono'],
            bg=self.colors['bg_dark'],
            fg=self.colors['accent_green'],
            relief='flat',
            borderwidth=0,
            insertbackground=self.colors['accent_cyan'],
            selectbackground=self.colors['accent_cyan'],
            selectforeground=self.colors['bg_dark']
        )
        
        # Custom scrollbar
        preview_scrollbar = tk.Scrollbar(
            preview_container,
            bg=self.colors['bg_medium'],
            troughcolor=self.colors['bg_dark'],
            activebackground=self.colors['accent_cyan']
        )
        preview_scrollbar.pack(side='right', fill='y')
        
        self.preview_text.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        self.preview_text.config(yscrollcommand=preview_scrollbar.set)
        preview_scrollbar.config(command=self.preview_text.yview)

        # Scan button with cyber styling
        button_frame = tk.Frame(self.preview_frame, bg=self.colors['bg_medium'])
        button_frame.pack(pady=(0, 15))
        
        scan_btn = tk.Button(
            button_frame,
            text="[>> INITIATE_SCAN <<]",
            command=self.scan_directory,
            bg=self.colors['accent_yellow'],
            fg=self.colors['bg_dark'],
            font=self.fonts['button'],
            relief='solid',
            bd=2,
            padx=20,
            pady=8,
            activebackground=self.colors['accent_orange'],
            activeforeground=self.colors['bg_dark']
        )
        scan_btn.pack()

    def create_options_section(self):
        """Create the options section."""
        # Main options frame
        options_main = tk.Frame(self.root, bg=self.colors['bg_dark'])
        options_main.pack(fill='x', padx=20, pady=(0, 10))
        
        # Options border
        options_border = tk.Frame(options_main, bg=self.colors['accent_green'], height=2)
        options_border.pack(fill='x')
        
        options_frame = tk.Frame(options_main, bg=self.colors['bg_light'], relief='solid', bd=1)
        options_frame.pack(fill='x', pady=(0, 5))
        
        # Title
        title_label = tk.Label(
            options_frame,
            text="[░░░ SYSTEM CONFIGURATION ░░░]",
            font=self.fonts['subheader'],
            fg=self.colors['accent_green'],
            bg=self.colors['bg_light']
        )
        title_label.pack(pady=(10, 15))

        # Options container
        options_container = tk.Frame(options_frame, bg=self.colors['bg_light'])
        options_container.pack(padx=20, pady=(0, 15))

        # Checkboxes for options
        self.rename_messy = tk.BooleanVar(value=True)
        self.create_subdirs = tk.BooleanVar(value=True)

        # Custom checkbox style
        rename_frame = tk.Frame(options_container, bg=self.colors['bg_light'])
        rename_frame.pack(fill='x', pady=(0, 8))
        
        rename_cb = tk.Checkbutton(
            rename_frame,
            text="[X] ENABLE_FILE_RENAMING >> (final, copy, v2, etc.)",
            variable=self.rename_messy,
            font=self.fonts['body'],
            fg=self.colors['text_secondary'],
            bg=self.colors['bg_light'],
            selectcolor=self.colors['bg_medium'],
            activebackground=self.colors['bg_light'],
            activeforeground=self.colors['accent_cyan']
        )
        rename_cb.pack(anchor='w')

        subdirs_frame = tk.Frame(options_container, bg=self.colors['bg_light'])
        subdirs_frame.pack(fill='x')
        
        subdirs_cb = tk.Checkbutton(
            subdirs_frame,
            text="[X] CREATE_CATEGORY_DIRECTORIES >> (organize into folders)",
            variable=self.create_subdirs,
            font=self.fonts['body'],
            fg=self.colors['text_secondary'],
            bg=self.colors['bg_light'],
            selectcolor=self.colors['bg_medium'],
            activebackground=self.colors['bg_light'],
            activeforeground=self.colors['accent_cyan']
        )
        subdirs_cb.pack(anchor='w')

    def create_progress_section(self):
        """Create the progress section."""
        # Main progress frame
        progress_main = tk.Frame(self.root, bg=self.colors['bg_dark'])
        progress_main.pack(fill='x', padx=20, pady=(0, 10))
        
        # Progress border
        progress_border = tk.Frame(progress_main, bg=self.colors['accent_yellow'], height=2)
        progress_border.pack(fill='x')
        
        progress_frame = tk.Frame(progress_main, bg=self.colors['bg_light'], relief='solid', bd=1)
        progress_frame.pack(fill='x', pady=(0, 5))
        
        # Title
        title_label = tk.Label(
            progress_frame,
            text="[▓▓▓ OPERATION STATUS ▓▓▓]",
            font=self.fonts['subheader'],
            fg=self.colors['accent_yellow'],
            bg=self.colors['bg_light']
        )
        title_label.pack(pady=(10, 15))

        # Status container
        status_container = tk.Frame(progress_frame, bg=self.colors['bg_light'])
        status_container.pack(fill='x', padx=20, pady=(0, 15))
        
        # Status label with terminal styling
        status_frame = tk.Frame(status_container, bg=self.colors['bg_dark'], relief='solid', bd=1)
        status_frame.pack(fill='x', pady=(0, 10))
        
        self.status_label = tk.Label(
            status_frame,
            textvariable=self.status_text,
            font=self.fonts['mono'],
            fg=self.colors['accent_green'],
            bg=self.colors['bg_dark']
        )
        self.status_label.pack(anchor='w', padx=8, pady=8)

        # Custom progress bar container
        progress_container = tk.Frame(status_container, bg=self.colors['bg_dark'], relief='solid', bd=1)
        progress_container.pack(fill='x')
        
        # Progress label
        progress_label = tk.Label(
            progress_container,
            text="PROGRESS: ",
            font=self.fonts['body'],
            fg=self.colors['text_primary'],
            bg=self.colors['bg_dark']
        )
        progress_label.pack(side='left', padx=(8, 0), pady=8)
        
        # Progress bar with retro styling
        self.progress_bar = ttk.Progressbar(
            progress_container,
            variable=self.progress_var,
            maximum=100,
            length=300,
            mode='determinate',
            style='Retro.Horizontal.TProgressbar'
        )
        self.progress_bar.pack(side='left', fill='x', expand=True, padx=8, pady=8)
        
        # Configure custom progress bar style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Retro.Horizontal.TProgressbar',
                       background=self.colors['accent_cyan'],
                       troughcolor=self.colors['bg_medium'],
                       borderwidth=1,
                       lightcolor=self.colors['accent_cyan'],
                       darkcolor=self.colors['accent_cyan'])

    def create_action_buttons(self):
        """Create the action buttons section."""
        # Main button container
        button_main = tk.Frame(self.root, bg=self.colors['bg_dark'])
        button_main.pack(fill='x', padx=20, pady=10)
        
        # Button border
        button_border = tk.Frame(button_main, bg=self.colors['accent_orange'], height=2)
        button_border.pack(fill='x')
        
        button_frame = tk.Frame(button_main, bg=self.colors['bg_medium'], relief='solid', bd=1)
        button_frame.pack(fill='x', pady=(0, 5))
        
        # Title
        title_label = tk.Label(
            button_frame,
            text="[>>> COMMAND INTERFACE <<<]",
            font=self.fonts['subheader'],
            fg=self.colors['accent_orange'],
            bg=self.colors['bg_medium']
        )
        title_label.pack(pady=(10, 15))
        
        # Buttons container
        buttons_container = tk.Frame(button_frame, bg=self.colors['bg_medium'])
        buttons_container.pack(pady=(0, 15))

        # Organize button with cyber styling
        self.organize_btn = tk.Button(
            buttons_container,
            text="[>> EXECUTE_ORGANIZATION <<]",
            command=self.start_organization,
            bg=self.colors['accent_green'],
            fg=self.colors['bg_dark'],
            font=self.fonts['button'],
            relief='solid',
            bd=3,
            padx=25,
            pady=12,
            activebackground=self.colors['accent_cyan'],
            activeforeground=self.colors['bg_dark']
        )
        self.organize_btn.pack(side='left', padx=10)

        # Stop button
        self.stop_btn = tk.Button(
            buttons_container,
            text="[ABORT]",
            command=self.stop_organization,
            bg='#cc0000',
            fg=self.colors['text_secondary'],
            font=self.fonts['button'],
            relief='solid',
            bd=3,
            padx=20,
            pady=12,
            state='disabled',
            activebackground='#ff3333',
            activeforeground=self.colors['text_secondary']
        )
        self.stop_btn.pack(side='left', padx=10)

        # Clear button
        clear_btn = tk.Button(
            buttons_container,
            text="[RESET_SYSTEM]",
            command=self.clear_all,
            bg=self.colors['bg_dark'],
            fg=self.colors['accent_magenta'],
            font=self.fonts['button'],
            relief='solid',
            bd=3,
            padx=20,
            pady=12,
            activebackground=self.colors['accent_magenta'],
            activeforeground=self.colors['bg_dark']
        )
        clear_btn.pack(side='right', padx=10)

    def create_results_section(self):
        """Create the results section."""
        # Main results frame
        results_main = tk.Frame(self.root, bg=self.colors['bg_dark'])
        results_main.pack(fill='x', padx=20, pady=(0, 20))
        
        # Results border
        results_border = tk.Frame(results_main, bg=self.colors['accent_magenta'], height=2)
        results_border.pack(fill='x')
        
        results_frame = tk.Frame(results_main, bg=self.colors['bg_light'], relief='solid', bd=1)
        results_frame.pack(fill='x', pady=(0, 5))
        
        # Title with dashboard styling
        title_label = tk.Label(
            results_frame,
            text="[■■■ MISSION STATISTICS ■■■]",
            font=self.fonts['subheader'],
            fg=self.colors['accent_magenta'],
            bg=self.colors['bg_light']
        )
        title_label.pack(pady=(10, 15))

        # Statistics dashboard
        stats_container = tk.Frame(results_frame, bg=self.colors['bg_light'])
        stats_container.pack(fill='x', padx=20, pady=(0, 15))
        
        # Create cyber-style stat displays
        stats_row = tk.Frame(stats_container, bg=self.colors['bg_light'])
        stats_row.pack()
        
        # Files moved stat box
        moved_box = tk.Frame(stats_row, bg=self.colors['bg_dark'], relief='solid', bd=2)
        moved_box.pack(side='left', padx=10)
        
        tk.Label(
            moved_box,
            text="FILES_MOVED:",
            font=self.fonts['body'],
            fg=self.colors['accent_green'],
            bg=self.colors['bg_dark']
        ).pack(padx=10, pady=(8, 0))

        self.moved_label = tk.Label(
            moved_box,
            textvariable=self.files_moved,
            font=self.fonts['subheader'],
            bg=self.colors['bg_dark'],
            fg=self.colors['accent_cyan']
        )
        self.moved_label.pack(padx=10, pady=(0, 8))

        # Files renamed stat box
        renamed_box = tk.Frame(stats_row, bg=self.colors['bg_dark'], relief='solid', bd=2)
        renamed_box.pack(side='left', padx=10)
        
        tk.Label(
            renamed_box,
            text="FILES_RENAMED:",
            font=self.fonts['body'],
            fg=self.colors['accent_yellow'],
            bg=self.colors['bg_dark']
        ).pack(padx=10, pady=(8, 0))

        self.renamed_label = tk.Label(
            renamed_box,
            textvariable=self.files_renamed,
            font=self.fonts['subheader'],
            bg=self.colors['bg_dark'],
            fg=self.colors['accent_orange']
        )
        self.renamed_label.pack(padx=10, pady=(0, 8))
        
        # System status indicator
        status_box = tk.Frame(stats_row, bg=self.colors['bg_dark'], relief='solid', bd=2)
        status_box.pack(side='left', padx=10)
        
        tk.Label(
            status_box,
            text="SYSTEM_STATUS:",
            font=self.fonts['body'],
            fg=self.colors['text_primary'],
            bg=self.colors['bg_dark']
        ).pack(padx=10, pady=(8, 0))
        
        tk.Label(
            status_box,
            text="ONLINE",
            font=self.fonts['subheader'],
            fg=self.colors['accent_green'],
            bg=self.colors['bg_dark']
        ).pack(padx=10, pady=(0, 8))

    def center_window(self):
        """Center the window on the screen."""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        pos_x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        pos_y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{pos_x}+{pos_y}')

    def browse_directory(self):
        """Open directory browser dialog."""
        directory = filedialog.askdirectory(
            title="Select Directory to Organize",
            initialdir=str(Path.home())
        )
        if directory:
            self.selected_directory.set(directory)

    def set_directory(self, path):
        """Set the directory path directly."""
        self.selected_directory.set(path)

    def scan_directory(self):
        """Scan the selected directory and show preview."""
        directory = self.selected_directory.get()
        if not directory or not Path(directory).exists():
            messagebox.showerror("Error", "Please select a valid directory first!")
            return

        self.preview_text.delete(1.0, tk.END)
        self.status_text.set("Scanning directory...")

        try:
            source_path = Path(directory)
            files = [f for f in source_path.iterdir() if f.is_file()]
            
            if not files:
                self.preview_text.insert(tk.END, "No files found in the directory.")
                self.status_text.set("No files to organize.")
                return

            # Analyze files
            category_counts = defaultdict(int)
            messy_count = 0
            
            preview_text = f"📁 Directory: {directory}\n"
            preview_text += f"📄 Found {len(files)} files\n\n"
            preview_text += "File Analysis:\n" + "="*50 + "\n\n"

            for file_path in files[:20]:  # Show first 20 files
                filename = file_path.name
                name_without_ext = file_path.stem
                extension = file_path.suffix
                
                category = self.get_file_category(extension)
                category_counts[category] += 1
                
                is_messy = self.is_messy_filename(name_without_ext)
                if is_messy:
                    messy_count += 1
                
                status = "📝 RENAME" if is_messy else "✅ KEEP"
                preview_text += f"{status} | {category:12} | {filename}\n"

            if len(files) > 20:
                preview_text += f"\n... and {len(files) - 20} more files\n"

            preview_text += f"\n\nSummary:\n" + "="*30 + "\n"
            for category, count in sorted(category_counts.items()):
                preview_text += f"{category}: {count} files\n"
            
            preview_text += f"\nFiles to rename: {messy_count}\n"

            self.preview_text.insert(tk.END, preview_text)
            self.status_text.set(f"Found {len(files)} files, {messy_count} will be renamed")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to scan directory: {str(e)}")
            self.status_text.set("Error scanning directory")

    def start_organization(self):
        """Start the file organization process in a separate thread."""
        directory = self.selected_directory.get()
        if not directory or not Path(directory).exists():
            messagebox.showerror("Error", "Please select a valid directory first!")
            return

        if self.organizing:
            return

        # Confirm before proceeding
        result = messagebox.askyesno(
            "Confirm Organization",
            f"This will organize files in:\n{directory}\n\nProceed?"
        )
        if not result:
            return

        self.organizing = True
        self.organize_btn.config(state='disabled')
        self.stop_btn.config(state='normal')
        
        # Reset statistics
        self.files_moved.set(0)
        self.files_renamed.set(0)
        self.progress_var.set(0)

        # Start organization in a separate thread
        self.organization_thread = threading.Thread(
            target=self.organize_files_thread,
            args=(directory,),
            daemon=True
        )
        self.organization_thread.start()

    def organize_files_thread(self, source_directory):
        """Thread function for organizing files."""
        try:
            source_path = Path(source_directory)
            files = [f for f in source_path.iterdir() if f.is_file()]
            
            if not files:
                self.root.after(0, lambda: self.status_text.set("No files to organize"))
                self.organization_complete()
                return

            total_files = len(files)
            
            for i, file_path in enumerate(files):
                if not self.organizing:  # Check if stopped
                    break
                
                try:
                    self.process_single_file(file_path, source_directory)
                    
                    # Update progress
                    progress = ((i + 1) / total_files) * 100
                    self.root.after(0, lambda p=progress: self.progress_var.set(p))
                    self.root.after(0, lambda f=file_path.name: self.status_text.set(f"Processing: {f}"))
                    
                except Exception as e:
                    print(f"Error processing {file_path.name}: {str(e)}")
                    continue

            self.organization_complete()

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Organization failed: {str(e)}"))
            self.organization_complete()

    def process_single_file(self, file_path, base_directory):
        """Process a single file - categorize, rename if needed, and move."""
        filename = file_path.name
        name_without_ext = file_path.stem
        extension = file_path.suffix

        # Determine category
        category = self.get_file_category(extension)

        # Create category folder if enabled
        if self.create_subdirs.get():
            category_folder = self.create_category_folder(base_directory, category)
        else:
            category_folder = base_directory

        # Decide on final filename
        if self.rename_messy.get() and self.is_messy_filename(name_without_ext):
            # Generate clean name
            new_filename = self.generate_clean_filename(category, extension)
            new_filename = self.get_unique_filename(category_folder, new_filename)
            
            # Update renamed count
            self.root.after(0, lambda: self.files_renamed.set(self.files_renamed.get() + 1))
        else:
            # Keep original name but ensure uniqueness
            new_filename = self.get_unique_filename(category_folder, filename)

        # Always move the file if category folders are enabled OR if filename changed
        needs_moving = (
            self.create_subdirs.get() and category_folder != base_directory
        ) or new_filename != filename
        
        if needs_moving:
            destination = Path(category_folder) / new_filename
            shutil.move(str(file_path), str(destination))
            
            # Update moved count
            self.root.after(0, lambda: self.files_moved.set(self.files_moved.get() + 1))

    def organization_complete(self):
        """Handle completion of organization."""
        self.organizing = False
        self.organize_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.progress_var.set(100)
        
        moved = self.files_moved.get()
        renamed = self.files_renamed.get()
        
        if moved > 0 or renamed > 0:
            self.status_text.set(f"✅ Complete! Moved: {moved}, Renamed: {renamed}")
            messagebox.showinfo(
                "Organization Complete!",
                f"Successfully organized files!\n\n"
                f"📁 Files moved: {moved}\n"
                f"📝 Files renamed: {renamed}\n\n"
                f"Your files are now organized!"
            )
        else:
            self.status_text.set("No files were moved or renamed")

    def stop_organization(self):
        """Stop the organization process."""
        self.organizing = False
        self.status_text.set("Stopping organization...")

    def clear_all(self):
        """Clear all data and reset the interface."""
        self.selected_directory.set("")
        self.preview_text.delete(1.0, tk.END)
        self.files_moved.set(0)
        self.files_renamed.set(0)
        self.progress_var.set(0)
        self.status_text.set("Ready to organize files!")

    # File processing helper methods (same as CLI version)
    def is_messy_filename(self, filename):
        """Check if a filename contains patterns that indicate it's messy."""
        filename_lower = filename.lower()
        
        # Check against messy patterns first
        for pattern in self.messy_patterns:
            if re.search(pattern, filename_lower):
                return True
        
        # Only consider very generic names as messy, not short meaningful names
        generic_names = ['file', 'document', 'image', 'untitled', 'new', 'copy', 'temp']
        if filename_lower in generic_names:
            return True
            
        # Don't consider single numbers or letters as messy - they might be intentional
        # Only flag if it's extremely short AND meaningless
        if len(filename) == 1 and not filename.isalnum():
            return True
            
        return False

    def get_file_category(self, file_extension):
        """Determine which category a file belongs to based on its extension."""
        file_extension = file_extension.lower()
        
        if file_extension == '.pdf':
            return 'PDFs'
        
        for category, extensions in self.file_categories.items():
            if file_extension in extensions:
                return category
        
        return 'Others'

    def generate_clean_filename(self, category, extension):
        """Generate a clean filename with today's date."""
        today = datetime.now().strftime("%Y-%m-%d")
        
        category_singular = {
            'Documents': 'Document',
            'Images': 'Image',
            'Videos': 'Video',
            'PDFs': 'PDF',
            'Archives': 'Archive',
            'Spreadsheets': 'Spreadsheet',
            'Presentations': 'Presentation',
            'Code': 'Code',
            'Audio': 'Audio',
            'Others': 'File'
        }.get(category, category)
        
        return f"{category_singular}_{today}{extension}"

    def get_unique_filename(self, directory, filename):
        """Ensure filename is unique by appending numbers if needed."""
        base_path = Path(directory) / filename
        
        if not base_path.exists():
            return filename
        
        name_part = base_path.stem
        extension = base_path.suffix
        
        counter = 1
        while True:
            new_filename = f"{name_part}({counter}){extension}"
            new_path = Path(directory) / new_filename
            
            if not new_path.exists():
                return new_filename
            
            counter += 1

    def create_category_folder(self, base_path, category):
        """Create a category folder if it doesn't exist."""
        category_path = Path(base_path) / category
        category_path.mkdir(exist_ok=True)
        return str(category_path)

def main():
    """Main function to run the GUI application."""
    root = tk.Tk()
    app = FileOrganizerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()