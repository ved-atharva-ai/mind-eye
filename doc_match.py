import os
from PyPDF2 import PdfReader
from docx import Document
import difflib

ALLOWED_DOC_EXTENSIONS = [".pdf", ".docx", ".doc"]

def extract_text_from_pdf(file_path):
    try:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        print(f"Error reading PDF {file_path}: {str(e)}")
        return None

def extract_text_from_docx(file_path):
    try:
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except Exception as e:
        print(f"Error reading DOCX {file_path}: {str(e)}")
        return None

def get_document_files(directory):
    matched_files = []
    total_docs = 0
    for root, _, files in os.walk(directory):
        for file in files:
            if any(file.lower().endswith(ext) for ext in ALLOWED_DOC_EXTENSIONS):
                total_docs += 1
                full_path = os.path.join(root, file)
                try:
                    if file.lower().endswith('.pdf'):
                        content = extract_text_from_pdf(full_path)
                    elif file.lower().endswith(('.docx', '.doc')):
                        content = extract_text_from_docx(full_path)
                    
                    if content:
                        matched_files.append((full_path, content))
                        print(f"Found valid document: {full_path}")
                    else:
                        print(f"Warning: Could not read document: {full_path}")
                except Exception as e:
                    print(f"Error processing {full_path}: {str(e)}")
    
    print(f"\nFound {total_docs} document files")
    print(f"Successfully loaded {len(matched_files)} valid documents")
    return matched_files

def find_duplicate_documents(doc_dir, similarity_threshold=0.95):
    document_pairs = get_document_files(doc_dir)
    if not document_pairs:
        print("No valid documents found.")
        return []

    duplicates = []
    processed_pairs = set()

    for i, (path1, content1) in enumerate(document_pairs):
        for j, (path2, content2) in enumerate(document_pairs[i+1:], i+1):
            if path1 != path2:
                # Create a sorted tuple to avoid duplicates
                pair = tuple(sorted([path1, path2]))
                if pair not in processed_pairs:
                    processed_pairs.add(pair)
                    
                    # Calculate similarity ratio
                    similarity = difflib.SequenceMatcher(None, content1, content2).ratio()
                    
                    if similarity >= similarity_threshold:
                        duplicates.append([
                            os.path.basename(path1),
                            os.path.basename(path2),
                            similarity
                        ])

    if duplicates:
        print("\nFound duplicate pairs [original, duplicate, similarity]:")
        for pair in duplicates:
            print(f"{pair}")
    else:
        print("No duplicate documents found.")
    
    return duplicates

if __name__ == "__main__":
    directory = "data"
    if not os.path.exists(directory):
        print(f"Error: Directory '{directory}' does not exist!")
        exit(1)
    print(f"\nSearching for documents in: {directory}")
    print(f"Allowed extensions: {', '.join(ALLOWED_DOC_EXTENSIONS)}")
    duplicates = find_duplicate_documents(directory)