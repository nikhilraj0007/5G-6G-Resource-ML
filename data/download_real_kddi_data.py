"""
Download Real KDDI 5G Dataset from ITU AI/ML in 5G Challenge
Problem Statement 032: Analysis on route information failure in IP core networks
"""

import os
import requests
import tarfile
from pathlib import Path
import shutil

def download_file(url, filename):
    """Download a file with progress indication."""
    print(f"📥 Downloading {filename}...")
    
    response = requests.get(url, stream=True)
    response.raise_for_status()
    
    total_size = int(response.headers.get('content-length', 0))
    downloaded = 0
    
    with open(filename, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    progress = (downloaded / total_size) * 100
                    print(f"\r📊 Progress: {progress:.1f}%", end='', flush=True)
    
    print(f"\n✅ Downloaded {filename}")

def extract_tar(filename, extract_path):
    """Extract tar.gz file."""
    print(f"📦 Extracting {filename}...")
    
    with tarfile.open(filename, 'r:gz') as tar:
        tar.extractall(extract_path)
    
    print(f"✅ Extracted {filename}")

def download_real_kddi_dataset():
    """Download the real KDDI 5G dataset from ITU challenge."""
    print("=" * 80)
    print("🌐 DOWNLOADING REAL KDDI 5G DATASET")
    print("=" * 80)
    print("Source: ITU AI/ML in 5G Challenge - Problem Statement 032")
    print("Dataset: Route information failure analysis in IP core networks")
    print("=" * 80)
    
    # Create data directory
    data_dir = Path("data/real_kddi")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    # Dataset URLs from ITU challenge
    datasets = {
        "data-for-learning.tar.gz": "https://www.ieice.org/~rising/AI-5G/dataset/theme1-KDDI/data-for-learning.tar.gz",
        "label-for-learning.tar.gz": "https://www.ieice.org/~rising/AI-5G/dataset/theme1-KDDI/label-for-learning.tar.gz",
        "data-for-evaluation.tar.gz": "https://www.ieice.org/~rising/AI-5G/dataset/theme1-KDDI/data-for-evaluation.tar.gz",
        "label-for-evaluation.tar.gz": "https://www.ieice.org/~rising/AI-5G/dataset/theme1-KDDI/label-for-evaluation.tar.gz"
    }
    
    # Download and extract each dataset
    for filename, url in datasets.items():
        filepath = data_dir / filename
        
        try:
            # Download file
            download_file(url, filepath)
            
            # Extract file
            extract_tar(filepath, data_dir)
            
            # Remove compressed file
            filepath.unlink()
            
        except Exception as e:
            print(f"❌ Error downloading {filename}: {e}")
            continue
    
    print("\n" + "=" * 80)
    print("✅ REAL KDDI DATASET DOWNLOAD COMPLETED!")
    print("=" * 80)
    
    # List downloaded files
    print("\n📁 Downloaded files:")
    for item in data_dir.rglob("*"):
        if item.is_file():
            print(f"  📄 {item.relative_to(data_dir)}")
    
    return data_dir

if __name__ == "__main__":
    download_real_kddi_dataset() 