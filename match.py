import os
import cv2
import numpy as np
import faiss
import os
import cv2
import numpy as np
import faiss

ALLOWED_EXTENSIONS = [".png", ".jpg", ".jpeg"]

def get_image_files(directory):
    matched_files = []
    total_images = 0
    for root, _, files in os.walk(directory):
        for file in files:
            if any(file.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS):
                total_images += 1
                full_path = os.path.join(root, file)
                try:
                    img = cv2.imread(full_path)
                    if img is not None:
                        matched_files.append(full_path)
                        print(f"Found valid image: {full_path}")
                    else:
                        print(f"Warning: Could not read image: {full_path}")
                except Exception as e:
                    print(f"Error processing {full_path}: {str(e)}")
    
    print(f"\nFound {total_images} image files")
    print(f"Successfully loaded {len(matched_files)} valid images")
    return matched_files


def extract_features(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return None
    img = cv2.resize(img, (256, 256))
    hist = cv2.calcHist([img], [0, 1, 2], None, [8, 8, 8],
                        [0, 256, 0, 256, 0, 256])
    hist = cv2.normalize(hist, hist).flatten()
    return hist.astype("float32")


def find_duplicates(image_dir, threshold=0.0001):
    image_paths = get_image_files(image_dir)
    if not image_paths:
        print("No images found.")
        return

    vectors = []
    valid_paths = []

    for path in image_paths:
        feat = extract_features(path)
        if feat is not None:
            vectors.append(feat)
            valid_paths.append(path)

    vectors = np.array(vectors)
    n, dim = vectors.shape

    index = faiss.IndexFlatL2(dim)
    index.add(vectors)

    print(f"Indexed {n} images. Searching for duplicates...")

    distances, indices = index.search(vectors, k=2)

    processed_pairs = set()
    duplicates = []

    for i in range(n):
        dist = distances[i][1]
        j = indices[i][1]
        if dist <= threshold:
            # Create a sorted tuple to avoid duplicates like (A,B) and (B,A)
            pair = tuple(sorted([valid_paths[i], valid_paths[j]]))
            if pair not in processed_pairs:
                processed_pairs.add(pair)
                # Get just the filenames for cleaner output
                orig_name = os.path.basename(pair[0])
                dup_name = os.path.basename(pair[1])
                duplicates.append([orig_name, dup_name])

    if duplicates:
        print("\nFound duplicate pairs [original, duplicate]:")
        for pair in duplicates:
            print(f"{pair}")
    else:
        print("No exact duplicates found.")
    
    return duplicates


if __name__ == "__main__":
    directory = "data"
    if not os.path.exists(directory):
        print(f"Error: Directory '{directory}' does not exist!")
        exit(1)
    print(f"\nSearching for images in: {directory}")
    print(f"Allowed extensions: {', '.join(ALLOWED_EXTENSIONS)}")
    duplicates = find_duplicates(directory)
    if duplicates:
        print("\nNon-identical duplicates:")
        for pair in duplicates:
            if pair[0] != pair[1]:
                print(f"[{pair[0]}, {pair[1]}]")
