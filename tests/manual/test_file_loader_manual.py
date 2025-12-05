"""
Manual test script for FileLoader.
Run this to test the file picker dialog.
"""

from src.file_loader import FileLoader

def main():
    print("Testing FileLoader...")
    print("=" * 50)
    
    loader = FileLoader()
    
    print("\nOpening file picker dialog...")
    print("Please select an audio file (or cancel to exit)")
    
    filepath = loader.prompt_for_audio_file()
    
    if filepath:
        print(f"\n✓ Successfully selected file:")
        print(f"  {filepath}")
    else:
        print("\n✗ File selection cancelled")
    
    loader.cleanup()
    print("\nTest complete!")

if __name__ == "__main__":
    main()
