# ============================================================================
# FILE 3: vector_store.py - RAG System with FAISS
# ============================================================================

from config import Config
import faiss
import numpy as np
from langchain.embeddings import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
import pickle
import os

class VectorStoreManager:
    """Manages FAISS vector store for RAG"""
    
    def __init__(self, config: Config):
        self.config = config
        self.embeddings = OpenAIEmbeddings(
            model=config.EMBEDDING_MODEL,
            openai_api_key=config.OPENAI_API_KEY
        )
        self.index = None
        self.documents = []
        self.metadata = []
        
    def build_knowledge_base(self, knowledge_data):
        """Build vector store from knowledge base"""
        try:
            # Split documents into chunks
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=500,
                chunk_overlap=50
            )
            
            for item in knowledge_data:
                chunks = text_splitter.split_text(item['content'])
                print(f"  {len(chunks)} chunks")
                for chunk in chunks:
                    self.documents.append(chunk)
                    self.metadata.append({
                        'category': item['category'],
                        'content': chunk
                    })
            
            # Generate embeddings
            embeddings_list = self.embeddings.embed_documents(self.documents)
            # print("embeddings list ", embeddings_list)
            embeddings_array = np.array(embeddings_list).astype('float32')
            
            # Create FAISS index
            dimension = embeddings_array.shape[1]
            self.index = faiss.IndexFlatL2(dimension)
            self.index.add(embeddings_array)
            
            print(f"✓ Vector store built with {len(self.documents)} chunks")
            return True
            
        except Exception as e:
            print(f"✗ Error building vector store: {e}")
            return False
    
    def search(self, query: str, k: int = 5):
        """Search for relevant documents"""
        try:
            if self.index is None:
                return []
            
            query_embedding = self.embeddings.embed_query(query)
            query_vector = np.array([query_embedding]).astype('float32')
            
            distances, indices = self.index.search(query_vector, k)
            
            results = []
            for idx, distance in zip(indices[0], distances[0]):
                if idx < len(self.documents):
                    results.append({
                        'content': self.documents[idx],
                        'metadata': self.metadata[idx],
                        'score': float(distance)
                    })
            
            return results
            
        except Exception as e:
            print(f"✗ Search error: {e}")
            return []
    
    # def save(self, path: str):
    def save(self):
        """Save vector store to disk"""
        try:
            path = self.config.VECTOR_STORE_PATH  # Get path from config
            os.makedirs(path, exist_ok=True)
            faiss.write_index(self.index, f"{path}/index.faiss")
            with open(f"{path}/documents.pkl", 'wb') as f:
                pickle.dump({'documents': self.documents, 'metadata': self.metadata}, f)
            print(f"✓ Vector store saved to {path}")
        except Exception as e:
            print(f"✗ Error saving vector store: {e}")
    
    def load(self):
        """Load vector store from disk"""
        try:
            path = self.config.VECTOR_STORE_PATH  # Get path from config

            self.index = faiss.read_index(f"{path}/index.faiss")
            with open(f"{path}/documents.pkl", 'rb') as f:
                data = pickle.load(f)
                self.documents = data['documents']
                self.metadata = data['metadata']
            print(f"✓ Vector store loaded from {path}")
            return True
        except Exception as e:
            print(f"✗ Error loading vector store: {e}")
            return False
