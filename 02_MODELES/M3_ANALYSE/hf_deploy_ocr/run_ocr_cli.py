import os
import sys
import json
import io

# Fix encoding for Windows
if sys.platform == 'win32':
    # Redirect stdout/stderr to avoid encoding issues with emojis
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Ensure we're in the right directory context for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

try:
    from analyseur_intelligent import AnalyseurIntelligent
except ImportError as e:
    print(f"---CERTIFICAT_JSON_START---\n{{\"success\": false, \"erreur\": \"Import Error: {str(e)}\"}}\n---CERTIFICAT_JSON_END---")
    sys.exit(1)

def main():
    if len(sys.argv) < 2:
        print("---CERTIFICAT_JSON_START---\n{\"success\": false, \"erreur\": \"File path required\"}\n---CERTIFICAT_JSON_END---")
        sys.exit(1)
        
    file_path = sys.argv[1]
    
    try:
        # Suppress print output from AnalyseurIntelligent by redirecting stdout temporarily
        old_stdout = sys.stdout
        
        # Initialize the intelligent analyzer
        print("INIT_START:", file=sys.__stdout__)
        sys.stdout = io.StringIO()
        analyzer = AnalyseurIntelligent()
        sys.stdout = old_stdout
        print("INIT_DONE:", file=sys.__stdout__)
        
        # Run analysis (suppress print output)
        print("ANALYSIS_START:", file=sys.__stdout__)
        sys.stdout = io.StringIO()
        sys.stderr = io.StringIO()
        result = analyzer.analyser(file_path)
        sys.stdout = old_stdout
        sys.stderr = sys.__stderr__
        print("ANALYSIS_DONE:", file=sys.__stdout__)
        
        # Provide clean JSON output bracketed by known strings so FastAPI can easily extract it using regex
        print("\n---CERTIFICAT_JSON_START---")
        print(json.dumps(result, ensure_ascii=False))
        print("---CERTIFICAT_JSON_END---\n")
        
    except Exception as e:
        sys.stdout = old_stdout if 'old_stdout' in locals() else sys.__stdout__
        sys.stderr = sys.__stderr__
        print(f"\n---CERTIFICAT_JSON_START---\n{{\"success\": false, \"erreur\": \"Execution Error: {str(e)}\"}}\n---CERTIFICAT_JSON_END---\n")
        sys.exit(1)

if __name__ == "__main__":
    main()
