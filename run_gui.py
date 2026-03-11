import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from gui_controller import main
    
    if __name__ == "__main__":
        exit(main())
        
except ImportError as e:
    print(f"Error: Failed to import required modules: {e}")
    print("Please make sure all required files are in the same directory:")
    print("- gui_controller.py")
    print("- login_gui.py")
    print("- admin_gui.py")
    print("- student_gui.py")
    print("- storage.py")
    print("- login_module.py")
    print("- admin_module.py")
    print("- student_module.py")
    print("- recommendation.py")
    sys.exit(1)
except Exception as e:
    print(f"Error starting GUI: {e}")
    sys.exit(1)


