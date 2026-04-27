"""Database utility functions for Supabase PostgreSQL integration."""

from supabase import create_client, Client
from config import settings
from typing import Optional, Dict, List
from datetime import datetime

# Initialize Supabase client
supabase: Client = create_client(settings.supabase_url, settings.supabase_key)


# ===========================
# User operations
# ===========================

def insert_user(email: str, password_hash: str) -> Optional[Dict]:
    """Insert new user into users table.

    Args:
        email: User email address
        password_hash: Hashed password

    Returns:
        Created user dict or None if failed
    """
    try:
        response = supabase.table("users").insert({
            "email": email,
            "password_hash": password_hash,
            "subscription_tier": "free",
            "remaining_free_questions": 8
        }).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error inserting user: {e}")
        return None


def get_user_by_email(email: str) -> Optional[Dict]:
    """Get user by email address.

    Args:
        email: User email

    Returns:
        User dict or None if not found
    """
    try:
        response = supabase.table("users").select("*").eq("email", email).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error getting user by email: {e}")
        return None


def get_user_by_id(user_id: str) -> Optional[Dict]:
    """Get user by user ID.

    Args:
        user_id: UUID of user

    Returns:
        User dict or None if not found
    """
    try:
        response = supabase.table("users").select("*").eq("id", user_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error getting user by id: {e}")
        return None


def update_user(user_id: str, **kwargs) -> Optional[Dict]:
    """Update user fields.

    Args:
        user_id: UUID of user
        **kwargs: Fields to update

    Returns:
        Updated user dict or None if failed
    """
    try:
        response = supabase.table("users").update(kwargs).eq("id", user_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error updating user: {e}")
        return None


def decrement_remaining_questions(user_id: str, count: int = 1) -> Optional[Dict]:
    """Decrement remaining free questions for user.

    Args:
        user_id: UUID of user
        count: Number of questions to decrement

    Returns:
        Updated user dict or None if failed
    """
    try:
        user = get_user_by_id(user_id)
        if not user:
            return None

        new_count = max(0, user.get("remaining_free_questions", 0) - count)
        return update_user(user_id, remaining_free_questions=new_count)
    except Exception as e:
        print(f"Error decrementing remaining questions: {e}")
        return None


# ===========================
# Conversation operations
# ===========================

def insert_conversation(user_id: str, title: str) -> Optional[Dict]:
    """Create a new conversation.

    Args:
        user_id: UUID of user
        title: Conversation title

    Returns:
        Created conversation dict or None if failed
    """
    try:
        response = supabase.table("conversations").insert({
            "user_id": user_id,
            "title": title
        }).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error inserting conversation: {e}")
        return None


def get_conversations(user_id: str) -> List[Dict]:
    """Get all conversations for a user.

    Args:
        user_id: UUID of user

    Returns:
        List of conversation dicts
    """
    try:
        response = supabase.table("conversations").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
        return response.data or []
    except Exception as e:
        print(f"Error getting conversations: {e}")
        return []


def get_conversation_by_id(conversation_id: str) -> Optional[Dict]:
    """Get a specific conversation.

    Args:
        conversation_id: UUID of conversation

    Returns:
        Conversation dict or None if not found
    """
    try:
        response = supabase.table("conversations").select("*").eq("id", conversation_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error getting conversation by id: {e}")
        return None


def update_conversation(conversation_id: str, **kwargs) -> Optional[Dict]:
    """Update conversation fields.

    Args:
        conversation_id: UUID of conversation
        **kwargs: Fields to update

    Returns:
        Updated conversation dict or None if failed
    """
    try:
        response = supabase.table("conversations").update(kwargs).eq("id", conversation_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error updating conversation: {e}")
        return None


# ===========================
# Message operations
# ===========================

def insert_message(conversation_id: str, role: str, content: str, cited_articles=None) -> Optional[Dict]:
    """Add message to conversation.

    Args:
        conversation_id: UUID of conversation
        role: Message role ("user" or "assistant")
        content: Message content
        cited_articles: Optional JSON of cited articles

    Returns:
        Created message dict or None if failed
    """
    try:
        response = supabase.table("messages").insert({
            "conversation_id": conversation_id,
            "role": role,
            "content": content,
            "cited_articles": cited_articles
        }).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error inserting message: {e}")
        return None


def get_messages(conversation_id: str) -> List[Dict]:
    """Get all messages in a conversation.

    Args:
        conversation_id: UUID of conversation

    Returns:
        List of message dicts
    """
    try:
        response = supabase.table("messages").select("*").eq("conversation_id", conversation_id).order("created_at", desc=False).execute()
        return response.data or []
    except Exception as e:
        print(f"Error getting messages: {e}")
        return []


def get_message_by_id(message_id: str) -> Optional[Dict]:
    """Get a specific message.

    Args:
        message_id: UUID of message

    Returns:
        Message dict or None if not found
    """
    try:
        response = supabase.table("messages").select("*").eq("id", message_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error getting message by id: {e}")
        return None


# ===========================
# Saved responses operations
# ===========================

def insert_saved_response(user_id: str, message_id: str, folder: str = "Senza categoria", tags: list = None) -> Optional[Dict]:
    """Save response to user's library.

    Args:
        user_id: UUID of user
        message_id: UUID of message to save
        folder: Folder name for organization
        tags: List of tags for categorization

    Returns:
        Created saved response dict or None if failed
    """
    try:
        response = supabase.table("saved_responses").insert({
            "user_id": user_id,
            "message_id": message_id,
            "folder": folder,
            "tags": tags or []
        }).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error inserting saved response: {e}")
        return None


def get_saved_responses(user_id: str) -> List[Dict]:
    """Get saved responses for a user.

    Args:
        user_id: UUID of user

    Returns:
        List of saved response dicts
    """
    try:
        response = supabase.table("saved_responses").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
        return response.data or []
    except Exception as e:
        print(f"Error getting saved responses: {e}")
        return []


def get_saved_responses_by_folder(user_id: str, folder: str) -> List[Dict]:
    """Get saved responses in a specific folder.

    Args:
        user_id: UUID of user
        folder: Folder name

    Returns:
        List of saved response dicts
    """
    try:
        response = supabase.table("saved_responses").select("*").eq("user_id", user_id).eq("folder", folder).order("created_at", desc=True).execute()
        return response.data or []
    except Exception as e:
        print(f"Error getting saved responses by folder: {e}")
        return []


def delete_saved_response(saved_response_id: str) -> bool:
    """Delete a saved response.

    Args:
        saved_response_id: UUID of saved response

    Returns:
        True if deleted, False if failed
    """
    try:
        response = supabase.table("saved_responses").delete().eq("id", saved_response_id).execute()
        return bool(response.data)
    except Exception as e:
        print(f"Error deleting saved response: {e}")
        return False


# ===========================
# Legal documents operations
# ===========================

def insert_legal_document(title: str, content: str, category: str, document_type: str, embedding_id: str = None, source_file: str = None) -> Optional[Dict]:
    """Insert legal document into knowledge base.

    Args:
        title: Document title
        content: Document content/text
        category: Document category (e.g., "Civile", "Penale")
        document_type: Type of document (e.g., "Legge", "Decreto")
        embedding_id: Optional embedding ID for vector search
        source_file: Optional source file path

    Returns:
        Created document dict or None if failed
    """
    try:
        response = supabase.table("legal_documents").insert({
            "title": title,
            "content": content,
            "category": category,
            "document_type": document_type,
            "embedding_id": embedding_id,
            "source_file": source_file
        }).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error inserting legal document: {e}")
        return None


def get_legal_documents(category: str = None) -> List[Dict]:
    """Get legal documents, optionally filtered by category.

    Args:
        category: Optional category filter

    Returns:
        List of document dicts
    """
    try:
        query = supabase.table("legal_documents").select("*")
        if category:
            query = query.eq("category", category)
        response = query.execute()
        return response.data or []
    except Exception as e:
        print(f"Error getting legal documents: {e}")
        return []


def get_legal_document_by_id(document_id: str) -> Optional[Dict]:
    """Get a specific legal document.

    Args:
        document_id: UUID of document

    Returns:
        Document dict or None if not found
    """
    try:
        response = supabase.table("legal_documents").select("*").eq("id", document_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error getting document by id: {e}")
        return None


def search_legal_documents(query_text: str) -> List[Dict]:
    """Search legal documents by title or category.

    Args:
        query_text: Search query

    Returns:
        List of matching document dicts
    """
    try:
        response = supabase.table("legal_documents").select("*").ilike("title", f"%{query_text}%").execute()
        return response.data or []
    except Exception as e:
        print(f"Error searching legal documents: {e}")
        return []


# ===========================
# Analysis requests operations
# ===========================

def insert_analysis_request(user_id: str, document_content: str, document_filename: str, analysis_type: str) -> Optional[Dict]:
    """Create a new analysis request.

    Args:
        user_id: UUID of user
        document_content: Content of document to analyze
        document_filename: Original filename
        analysis_type: Type of analysis ("quick", "detailed", etc.)

    Returns:
        Created analysis request dict or None if failed
    """
    try:
        response = supabase.table("analysis_requests").insert({
            "user_id": user_id,
            "document_content": document_content,
            "document_filename": document_filename,
            "analysis_type": analysis_type
        }).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error inserting analysis request: {e}")
        return None


def get_analysis_requests(user_id: str) -> List[Dict]:
    """Get analysis requests for a user.

    Args:
        user_id: UUID of user

    Returns:
        List of analysis request dicts
    """
    try:
        response = supabase.table("analysis_requests").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
        return response.data or []
    except Exception as e:
        print(f"Error getting analysis requests: {e}")
        return []


def get_analysis_request_by_id(request_id: str) -> Optional[Dict]:
    """Get a specific analysis request.

    Args:
        request_id: UUID of analysis request

    Returns:
        Analysis request dict or None if not found
    """
    try:
        response = supabase.table("analysis_requests").select("*").eq("id", request_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error getting analysis request by id: {e}")
        return None


def update_analysis_request(request_id: str, **kwargs) -> Optional[Dict]:
    """Update analysis request (e.g., set result_pdf).

    Args:
        request_id: UUID of analysis request
        **kwargs: Fields to update

    Returns:
        Updated analysis request dict or None if failed
    """
    try:
        response = supabase.table("analysis_requests").update(kwargs).eq("id", request_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error updating analysis request: {e}")
        return None


# ===========================
# Quiz progress operations
# ===========================

def insert_quiz_progress(user_id: str, quiz_id: str, score: int) -> Optional[Dict]:
    """Record quiz completion.

    Args:
        user_id: UUID of user
        quiz_id: Quiz identifier
        score: Quiz score

    Returns:
        Created quiz progress dict or None if failed
    """
    try:
        response = supabase.table("quiz_progress").insert({
            "user_id": user_id,
            "quiz_id": quiz_id,
            "score": score
        }).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error inserting quiz progress: {e}")
        return None


def get_quiz_progress(user_id: str) -> List[Dict]:
    """Get quiz progress for a user.

    Args:
        user_id: UUID of user

    Returns:
        List of quiz progress dicts
    """
    try:
        response = supabase.table("quiz_progress").select("*").eq("user_id", user_id).order("completed_at", desc=True).execute()
        return response.data or []
    except Exception as e:
        print(f"Error getting quiz progress: {e}")
        return []


def get_quiz_progress_by_id(quiz_id: str, user_id: str) -> Optional[Dict]:
    """Get specific quiz progress.

    Args:
        quiz_id: Quiz identifier
        user_id: UUID of user

    Returns:
        Quiz progress dict or None if not found
    """
    try:
        response = supabase.table("quiz_progress").select("*").eq("quiz_id", quiz_id).eq("user_id", user_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error getting quiz progress by id: {e}")
        return None


# ===========================
# Connection test
# ===========================

def test_connection() -> bool:
    """Test Supabase connection by attempting a simple query.

    Returns:
        True if connection successful, False otherwise
    """
    try:
        response = supabase.table("users").select("*").limit(1).execute()
        return True
    except Exception as e:
        print(f"Supabase connection failed: {e}")
        return False
