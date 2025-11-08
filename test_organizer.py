#!/usr/bin/env python3
"""
Test script for File Organizer functionality
"""

import sys
from pathlib import Path
sys.path.append('.')
from file_organizer import FileOrganizer

def test_organizer():
    """Test the file organizer with our test files."""
    print("🧪 TESTING FILE ORGANIZER CORE FUNCTIONALITY")
    print("=" * 50)
    
    organizer = FileOrganizer()
    test_dir = "TestFolder"
    
    if not Path(test_dir).exists():
        print("❌ TestFolder not found!")
        return False
    
    # Test file categorization
    test_files = {
        'photo1.jpg': 'Images',
        'final_report.docx': 'Documents', 
        'copy.png': 'Images',
        'script.py': 'Code',
        'document.pdf': 'PDFs'
    }
    
    print("🔍 Testing file categorization:")
    for filename, expected_category in test_files.items():
        name_part = Path(filename).stem
        extension = Path(filename).suffix
        
        category = organizer.get_file_category(extension)
        is_messy = organizer.is_messy_filename(name_part)
        
        print(f"  {filename:20} → Category: {category:10} | Messy: {is_messy}")
        
        if category != expected_category:
            print(f"    ❌ WRONG! Expected {expected_category}")
    
    print("\n🔧 Testing messy filename detection:")
    messy_tests = {
        'photo1': False,  # Should NOT be messy
        'final_report': True,  # Should be messy (contains 'final')
        'copy': True,  # Should be messy (contains 'copy')
        'script': False,  # Should NOT be messy
        'document': True  # Should be messy (generic name)
    }
    
    for filename, should_be_messy in messy_tests.items():
        is_messy = organizer.is_messy_filename(filename)
        status = "✅ CORRECT" if is_messy == should_be_messy else "❌ WRONG"
        print(f"  {filename:15} → Messy: {is_messy:5} | {status}")
    
    print(f"\n🚀 Now organizing files in {test_dir}...")
    try:
        organizer.organize_files(test_dir)
        print("\n✅ Organization completed successfully!")
        return True
    except Exception as e:
        print(f"\n❌ Organization failed: {e}")
        return False

if __name__ == "__main__":
    test_organizer()