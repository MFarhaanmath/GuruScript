import sys
import os
from core import run_code

def main():
    if len(sys.argv) < 2:
        print('Usage: guru <filename.guru>')
        sys.exit(1)
        
    filepath = sys.argv[1]
    if not filepath.endswith('.guru'):
        print("Error: Guruscript files must end with the '.guru' extension!")
        sys.exit(1)
        
    if not os.path.exists(filepath):
        print(f"Error: File '{filepath}' not found.")
        sys.exit(1)

    with open(filepath, 'r') as file:
        code = file.read()
        
    run_code(code, str(filepath))

if __name__ == '__main__':
    main()
