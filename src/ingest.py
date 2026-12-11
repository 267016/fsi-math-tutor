import os
import glob
import pymupdf4llm
import chromadb
from sentence_transformers import SentenceTransformer

# Načtení lokálního vícejazyčného modelu (umí výborně česky, běží bez limitů)
print("Načítám lokální embedding model...")
embed_model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

chroma_client = chromadb.PersistentClient(path="./data/chroma_db")
collection = chroma_client.get_or_create_collection(name="fsi_matematika")

def chunk_text(text, chunk_size=1500, overlap=200):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

def process_pdfs():
    pdf_files = glob.glob("./data/raw/**/*.pdf", recursive=True)
    print(f"Nalezeno {len(pdf_files)} PDF souborů.")

    for file_path in pdf_files:
        category = os.path.basename(os.path.dirname(file_path))
        filename = os.path.basename(file_path)

        existing = collection.get(ids=[f"{filename}_0"])
        if existing and existing["ids"]:
            print(f"Přeskakuji (již v DB): [{category}] {filename}")
            continue

        print(f"Zpracovávám: [{category}] {filename}")

        try:
            md_text = pymupdf4llm.to_markdown(file_path)
            chunks = [c for c in chunk_text(md_text) if c.strip()]
            
            if not chunks:
                continue

            # Výpočet embeddingů lokálně na CPU (žádné API limity!)
            embeddings = embed_model.encode(chunks).tolist()

            ids = [f"{filename}_{i}" for i in range(len(chunks))]
            metadatas = [{"kategorie": category, "soubor": filename} for _ in chunks]

            collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=chunks,
                metadatas=metadatas
            )
        except Exception as e:
            print(f"Chyba u souboru {filename}: {e}")

    print("Hotovo! Celá znalostní báze je připravena.")

if __name__ == "__main__":
    process_pdfs()