#!/usr/bin/env python3
"""
File Organizer - A Student-Friendly File Organization Tool
==========================================================

This script automatically organizes messy files by:
1. Scanning a chosen directory (like Downloads)
2. Detecting file types and moving them to appropriate subfolders
3. Renaming files with messy names to clean, dated format
4. Preventing file overwrites by adding numbers when needed

Usage: python file_organizer.py

Author: AI Assistant
Date: 2025-10-03
"""

import os
import shutil
from datetime import datetime
import re
from pathlib import Path
from collections import defaultdict

class FileOrganizer:
    def __init__(self):
        """Initialize the file organizer with category mappings and messy name patterns."""
        
        # File type categories - maps file extensions to folder names
        self.file_categories = {
            # Documents (removed PDF to avoid conflict)
            'Documents': ['.docx', '.doc', '.txt', '.rtf', '.odt', 
                         '.pages', '.tex', '.wpd', '.wps'],
            
            # Images
            'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif',
                      '.svg', '.webp', '.ico', '.raw', '.psd'],
            
            # Code files
            'Code': ['.py', '.js', '.html', '.css', '.java', '.cpp', '.c', '.h',
                    '.php', '.rb', '.go', '.rs', '.swift', '.kt', '.ts', '.jsx',
                    '.vue', '.xml', '.json', '.yml', '.yaml', '.sql'],
            
            # PDFs (separate category as requested)
            'PDFs': ['.pdf'],
            
            # Videos
            'Videos': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm',
                      '.m4v', '.3gp', '.ogv'],
            
            # Audio
            'Audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a',
                     '.opus'],
            
            # Archives
            'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz',
                        '.tar.gz', '.tar.bz2'],
            
            # Spreadsheets
            'Spreadsheets': ['.xlsx', '.xls', '.csv', '.ods', '.numbers'],
            
            # Presentations
            'Presentations': ['.pptx', '.ppt', '.odp', '.key']
        }
        
        # Patterns that indicate a messy filename
        self.messy_patterns = [
            r'final\d*', r'copy\d*', r'new\d*', r'v\d+', r'version\d*',
            r'draft\d*', r'temp\d*', r'backup\d*', r'\(\d+\)', r'untitled\d*',
            r'document\d*', r'file\d*', r'image\d*'
        ]
        
        # Statistics tracking
        self.stats = {
            'files_moved': 0,
            'files_renamed': 0,
            'categories_created': set(),
            'errors': []
        }

    def is_messy_filename(self, filename):
        """
        Check if a filename contains patterns that indicate it's messy.
        
        Args:
            filename (str): The filename to check (without extension)
            
        Returns:
            bool: True if the filename appears to be messy
        """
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
        """
        Determine which category a file belongs to based on its extension.
        
        Args:
            file_extension (str): File extension (e.g., '.txt')
            
        Returns:
            str: Category name or 'Others' if not found
        """
        file_extension = file_extension.lower()
        
        # Special handling for PDFs - they get their own folder
        if file_extension == '.pdf':
            return 'PDFs'
        
        # Check all other categories
        for category, extensions in self.file_categories.items():
            if file_extension in extensions:
                return category
        
        return 'Others'

    def generate_clean_filename(self, category, extension):
        """
        Generate a clean filename with today's date.
        
        Args:
            category (str): File category
            extension (str): File extension
            
        Returns:
            str: Clean filename in format Category_YYYY-MM-DD.ext
        """
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Use singular form for cleaner names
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
        """
        Ensure filename is unique by appending numbers if needed.
        
        Args:
            directory (str): Target directory path
            filename (str): Desired filename
            
        Returns:
            str: Unique filename that won't overwrite existing files
        """
        base_path = Path(directory) / filename
        
        if not base_path.exists():
            return filename
        
        # Extract name and extension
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
        """
        Create a category folder if it doesn't exist.
        
        Args:
            base_path (str): Base directory path
            category (str): Category folder name
            
        Returns:
            str: Full path to the category folder
        """
        category_path = Path(base_path) / category
        category_path.mkdir(exist_ok=True)
        self.stats['categories_created'].add(category)
        return str(category_path)

    def organize_files(self, source_directory):
        """
        Main function to organize all files in the specified directory.
        
        Args:
            source_directory (str): Path to the directory to organize
        """
        source_path = Path(source_directory)
        
        if not source_path.exists():
            print(f"❌ Error: Directory '{source_directory}' does not exist!")
            return
        
        if not source_path.is_dir():
            print(f"❌ Error: '{source_directory}' is not a directory!")
            return
        
        print(f"🔍 Scanning directory: {source_directory}")
        print("=" * 60)
        
        # Get all files in the directory (not subdirectories)
        files = [f for f in source_path.iterdir() if f.is_file()]
        
        if not files:
            print("📂 No files found to organize!")
            return
        
        print(f"Found {len(files)} files to process...\n")
        
        # Process each file
        for file_path in files:
            try:
                self.process_single_file(file_path, source_directory)
            except Exception as e:
                error_msg = f"Error processing {file_path.name}: {str(e)}"
                self.stats['errors'].append(error_msg)
                print(f"⚠️  {error_msg}")
        
        # Print final summary
        self.print_summary()

    def process_single_file(self, file_path, base_directory):
        """
        Process a single file - categorize, rename if needed, and move.
        
        Args:
            file_path (Path): Path object of the file to process
            base_directory (str): Base directory where category folders are created
        """
        filename = file_path.name
        name_without_ext = file_path.stem
        extension = file_path.suffix
        
        # Determine category
        category = self.get_file_category(extension)
        
        # Create category folder
        category_folder = self.create_category_folder(base_directory, category)
        
        # Decide on final filename
        if self.is_messy_filename(name_without_ext):
            # Generate clean name
            new_filename = self.generate_clean_filename(category, extension)
            new_filename = self.get_unique_filename(category_folder, new_filename)
            
            print(f"📝 Renaming: {filename} → {new_filename}")
            self.stats['files_renamed'] += 1
        else:
            # Keep original name but ensure uniqueness
            new_filename = self.get_unique_filename(category_folder, filename)
            if new_filename != filename:
                print(f"📝 Preventing overwrite: {filename} → {new_filename}")
        
        # Move the file
        destination = Path(category_folder) / new_filename
        shutil.move(str(file_path), str(destination))
        
        print(f"📁 Moved to: {category}/{new_filename}")
        self.stats['files_moved'] += 1
        print()  # Empty line for readability

    def print_summary(self):
        """Print a comprehensive summary of the organization process."""
        print("=" * 60)
        print("🎉 FILE ORGANIZATION COMPLETE!")
        print("=" * 60)
        
        print(f"📊 SUMMARY:")
        print(f"   • Files moved: {self.stats['files_moved']}")
        print(f"   • Files renamed: {self.stats['files_renamed']}")
        print(f"   • Categories created: {len(self.stats['categories_created'])}")
        
        if self.stats['categories_created']:
            print(f"   • Folders: {', '.join(sorted(self.stats['categories_created']))}")
        
        if self.stats['errors']:
            print(f"\n⚠️  ERRORS ({len(self.stats['errors'])}):")
            for error in self.stats['errors']:
                print(f"   • {error}")
        
        print("\n✅ Your files are now organized and ready to use!")

def get_user_directory():
    """
    Get the directory to organize from user input.
    
    Returns:
        str: Path to the directory to organize
    """
    print("🗂️  FILE ORGANIZER - Student Edition")
    print("=" * 40)
    print("This script will help you organize messy files automatically!")
    print()
    
    # Suggest common directories
    home = Path.home()
    common_dirs = {
        '1': home / 'Downloads',
        '2': home / 'Desktop',
        '3': home / 'Documents',
        '4': Path.cwd()  # Current directory
    }
    
    print("Choose a directory to organize:")
    print(f"1. Downloads folder ({common_dirs['1']})")
    print(f"2. Desktop ({common_dirs['2']})")
    print(f"3. Documents ({common_dirs['3']})")
    print(f"4. Current directory ({common_dirs['4']})")
    print("5. Enter custom path")
    print()
    
    while True:
        choice = input("Enter your choice (1-5): ").strip()
        
        if choice in ['1', '2', '3', '4']:
            selected_dir = common_dirs[choice]
            if selected_dir.exists():
                return str(selected_dir)
            else:
                print(f"❌ Directory doesn't exist: {selected_dir}")
                continue
        
        elif choice == '5':
            custom_path = input("Enter the full path to organize: ").strip()
            if Path(custom_path).exists():
                return custom_path
            else:
                print(f"❌ Directory doesn't exist: {custom_path}")
                continue
        
        else:
            print("❌ Invalid choice. Please enter 1-5.")

def main():
    """Main function - entry point of the script."""
    try:
        # Get directory from user
        directory_to_organize = get_user_directory()
        
        print(f"\n🚀 Starting organization of: {directory_to_organize}")
        
        # Confirm before proceeding
        confirm = input("\nProceed with file organization? (y/N): ").lower()
        if confirm not in ['y', 'yes']:
            print("❌ Operation cancelled by user.")
            return
        
        print()  # Empty line for better formatting
        
        # Create organizer and run
        organizer = FileOrganizer()
        organizer.organize_files(directory_to_organize)
        
    except KeyboardInterrupt:
        print("\n\n❌ Operation cancelled by user (Ctrl+C)")
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        print("Please check your directory path and try again.")

if __name__ == "__main__":
    main()