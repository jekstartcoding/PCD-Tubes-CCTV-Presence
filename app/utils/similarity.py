"""
Similarity computation utilities
"""
import numpy as np
from typing import List, Tuple


def cosine_similarity(embedding1: np.ndarray, embedding2: np.ndarray) -> float:
    """
    Calculate cosine similarity between two embeddings
    
    Formula: score = dot(a, b) / (||a|| * ||b||)
    
    Args:
        embedding1: First embedding vector
        embedding2: Second embedding vector
        
    Returns:
        Similarity score between 0 and 1
    """
    # Normalize embeddings
    embedding1 = embedding1 / np.linalg.norm(embedding1)
    embedding2 = embedding2 / np.linalg.norm(embedding2)
    
    # Calculate cosine similarity
    similarity = np.dot(embedding1, embedding2)
    
    return float(similarity)


def find_best_match(query_embedding: np.ndarray, 
                    database_embeddings: List[np.ndarray],
                    threshold: float = 0.6) -> Tuple[int, float]:
    """
    Find best matching embedding from database
    
    Args:
        query_embedding: Query embedding to match
        database_embeddings: List of database embeddings
        threshold: Minimum similarity threshold
        
    Returns:
        Tuple of (best_index, best_score). Returns (-1, 0.0) if no match
    """
    if not database_embeddings:
        return -1, 0.0
    
    best_score = -1.0
    best_index = -1
    
    for idx, db_embedding in enumerate(database_embeddings):
        score = cosine_similarity(query_embedding, db_embedding)
        
        if score > best_score:
            best_score = score
            best_index = idx
    
    # Check threshold
    if best_score < threshold:
        return -1, 0.0
    
    return best_index, best_score


def batch_cosine_similarity(query_embedding: np.ndarray, 
                            database_embeddings: np.ndarray) -> np.ndarray:
    """
    Calculate cosine similarity between query and multiple database embeddings
    
    Args:
        query_embedding: Query embedding (1D array)
        database_embeddings: Database embeddings (2D array, N x D)
        
    Returns:
        Array of similarity scores
    """
    # Normalize query
    query_norm = query_embedding / np.linalg.norm(query_embedding)
    
    # Normalize database embeddings
    db_norms = np.linalg.norm(database_embeddings, axis=1, keepdims=True)
    db_normalized = database_embeddings / db_norms
    
    # Calculate similarities
    similarities = np.dot(db_normalized, query_norm)
    
    return similarities
