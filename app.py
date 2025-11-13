import streamlit as st
import os
from match import find_duplicates
from doc_match import find_duplicate_documents
import shutil

st.set_page_config(page_title="File Duplicate Detector", layout="wide")
st.title("File Duplicate Detector")

def save_uploaded_files(uploaded_files, directory):
    saved_files = []
    for uploaded_file in uploaded_files:
        file_path = os.path.join(directory, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        saved_files.append(file_path)
    return saved_files

# Create sidebar for settings
with st.sidebar:
    st.header("Settings")
    file_type = st.radio(
        "Select file type to analyze",
        ("Documents", "Images")
    )
    
    if file_type == "Documents":
        similarity_threshold = st.slider(
            "Similarity Threshold",
            min_value=0.0,
            max_value=1.0,
            value=0.95,
            help="Documents with similarity above this threshold will be considered duplicates"
        )

# Main content area
st.header(f"Upload {file_type}")

if file_type == "Images":
    uploaded_files = st.file_uploader(
        "Choose images...", 
        type=['png', 'jpg', 'jpeg'], 
        accept_multiple_files=True
    )
    file_type_desc = "images"
else:
    uploaded_files = st.file_uploader(
        "Choose documents...", 
        type=['pdf', 'docx', 'doc'], 
        accept_multiple_files=True
    )
    file_type_desc = "documents"

if uploaded_files:
    # Create a temporary directory for uploaded files
    upload_dir = "temp_uploads"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    
    # Save uploaded files and get their paths
    saved_files = save_uploaded_files(uploaded_files, upload_dir)
    st.success(f"Successfully uploaded {len(saved_files)} {file_type_desc}!")
    
    # Add find duplicates button
    if st.button("Find Duplicates"):
        try:
            with st.spinner(f'Analyzing {file_type_desc}...'):
                if file_type == "Images":
                    duplicates = find_duplicates(upload_dir)
                    
                    if duplicates:
                        st.header("Found Duplicate Images")
                        for pair in duplicates:
                            if pair[0] != pair[1]:  # Show only non-identical pairs
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.subheader("Original")
                                    st.image(os.path.join(upload_dir, pair[0]))
                                    st.caption(pair[0])
                                with col2:
                                    st.subheader("Duplicate")
                                    st.image(os.path.join(upload_dir, pair[1]))
                                    st.caption(pair[1])
                                st.divider()
                    else:
                        st.info("No duplicate images found!")
                
                else:  # Documents
                    duplicates = find_duplicate_documents(upload_dir, similarity_threshold)
                    
                    if duplicates:
                        st.header("Found Duplicate Documents")
                        for original, duplicate, similarity in duplicates:
                            if original != duplicate:  # Show only non-identical pairs
                                st.markdown(f"### Similarity: {similarity:.1%}")
                                cols = st.columns(2)
                                with cols[0]:
                                    st.markdown("**Original Document:**")
                                    st.markdown(f"📄 `{original}`")
                                with cols[1]:
                                    st.markdown("**Duplicate Document:**")
                                    st.markdown(f"📄 `{duplicate}`")
                                st.divider()
                    else:
                        st.info("No duplicate documents found!")
        
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
        finally:
            # Cleanup temporary files
            if os.path.exists(upload_dir):
                shutil.rmtree(upload_dir)

else:
    st.info(f"Please upload some {file_type_desc} to get started!")

# Instructions in sidebar
with st.sidebar:
    st.header("Instructions")
    st.markdown("""
    1. Select file type (Documents/Images)
    2. Upload your files using the browser
    3. Click 'Find Duplicates' to analyze
    4. View results below
    """)
    
    st.header("Supported Formats")
    if file_type == "Images":
        st.markdown("""
        - PNG (.png)
        - JPEG (.jpg, .jpeg)
        """)
    else:
        st.markdown("""
        - PDF (.pdf)
        - Word (.docx, .doc)
        """)
