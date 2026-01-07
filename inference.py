"""
Inference script with extraction
"""

import argparse
import json
import os
import sys
from main import MedicalPDFProcessor

def main():
    parser = argparse.ArgumentParser(
        description='Medical PDF Processor - Extract structured information from orthopedic research articles',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --pdf "article.pdf" --display
  %(prog)s --pdf "article.pdf" --output "result.json"
  %(prog)s --folder "pdfs/" --output "all_results.json"
        """
    )
    
    parser.add_argument('--pdf', type=str, help='Path to single PDF file')
    parser.add_argument('--folder', type=str, help='Path to folder containing PDFs')
    parser.add_argument('--output', type=str, default=None, help='Output JSON file')
    parser.add_argument('--display', action='store_true', help='Display results in terminal')
    parser.add_argument('--verbose', action='store_true', help='Show detailed processing information')
    
    args = parser.parse_args()
    
    # Validate inputs
    if not args.pdf and not args.folder:
        print("Error: You must specify either --pdf or --folder")
        sys.exit(1)
    
    if args.pdf and args.folder:
        print("Error: Specify either --pdf or --folder, not both")
        sys.exit(1)
    
    processor = MedicalPDFProcessor()
    results = []
    
    try:
        if args.pdf:
            # Process single PDF
            if not os.path.exists(args.pdf):
                print(f"Error: PDF file '{args.pdf}' not found")
                sys.exit(1)
            
            result = processor.process_pdf(args.pdf)
            results.append(result)
            
        else:
            # Process folder
            if not os.path.isdir(args.folder):
                print(f"Error: Folder '{args.folder}' not found")
                sys.exit(1)
            
            results = processor.process_folder(args.folder)
        
        # Save results if output specified
        if args.output:
            processor.save_results(results, args.output)
        
        # Display results
        if args.display:
            for i, result in enumerate(results):
                print("\n" + "="*70)
                print(f"RESULT {i+1}: {result['filename']}")
                print("="*70)
                
                print(f"\nREGION(S):")
                for region in result['region']:
                    print(f"   • {region}")
                
                print(f"\nFRACTURE TYPE(S):")
                for ft in result['fracture_type']:
                    print(f"   • {ft}")
                
                print(f"\nLOCALISATION(S):")
                for loc in result['localisation']:
                    print(f"   • {loc}")
                
                print(f"\nABSTRACT:")
                print(f"   {result['abstract'][:400]}..." if len(result['abstract']) > 400 else f"   {result['abstract']}")
                
                print(f"\nCONCLUSION:")
                print(f"   {result['conclusion'][:300]}..." if len(result['conclusion']) > 300 else f"   {result['conclusion']}")
                
                print(f"\nSUMMARY:")
                print(f"   {result['summary']}")
                print("="*70)
        
        # If no display and no output file, print JSON
        if not args.display and not args.output:
            print(json.dumps(results, indent=2, ensure_ascii=False))
        
        print(f"\nProcessing complete! Processed {len(results)} article(s).")
        
    except Exception as e:
        print(f"Error during processing: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()