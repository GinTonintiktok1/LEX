"""Database utility tests for Supabase integration."""

import pytest
from datetime import datetime
from utils.db import (
    insert_user, get_user_by_email, get_user_by_id, update_user,
    insert_conversation, get_conversations, get_conversation_by_id,
    insert_message, get_messages, get_message_by_id,
    insert_saved_response, get_saved_responses,
    insert_legal_document, get_legal_documents, search_legal_documents,
    insert_analysis_request, get_analysis_requests,
    insert_quiz_progress, get_quiz_progress,
    test_connection
)


class TestConnection:
    """Test Supabase connection."""

    def test_supabase_connection(self):
        """Test that Supabase connection is working."""
        result = test_connection()
        assert result is True, "Failed to connect to Supabase"


class TestUserOperations:
    """Test user database operations."""

    def test_insert_and_get_user(self):
        """Test user creation and retrieval."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")

        assert user is not None, "Failed to insert user"
        assert user['email'] == email
        assert user['subscription_tier'] == 'free'
        assert user['remaining_free_questions'] == 8

    def test_get_user_by_email(self):
        """Test user lookup by email."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        inserted_user = insert_user(email, "hashed_password")

        found_user = get_user_by_email(email)
        assert found_user is not None, "Failed to find user by email"
        assert found_user['id'] == inserted_user['id']
        assert found_user['email'] == email

    def test_get_user_by_id(self):
        """Test user lookup by ID."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        inserted_user = insert_user(email, "hashed_password")

        found_user = get_user_by_id(inserted_user['id'])
        assert found_user is not None, "Failed to find user by ID"
        assert found_user['email'] == email

    def test_get_nonexistent_user(self):
        """Test getting a user that doesn't exist."""
        found_user = get_user_by_email("nonexistent@test.com")
        assert found_user is None

    def test_update_user(self):
        """Test updating user fields."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")

        updated_user = update_user(user['id'], subscription_tier="pro")
        assert updated_user is not None, "Failed to update user"
        assert updated_user['subscription_tier'] == "pro"

        # Verify persistence
        fetched_user = get_user_by_id(user['id'])
        assert fetched_user['subscription_tier'] == "pro"


class TestConversationOperations:
    """Test conversation database operations."""

    def test_insert_conversation(self):
        """Test conversation creation."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")

        conv = insert_conversation(user['id'], "Successioni")
        assert conv is not None, "Failed to insert conversation"
        assert conv['user_id'] == user['id']
        assert conv['title'] == "Successioni"

    def test_get_conversations(self):
        """Test retrieving user conversations."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")

        insert_conversation(user['id'], "Conversation 1")
        insert_conversation(user['id'], "Conversation 2")

        convs = get_conversations(user['id'])
        assert len(convs) >= 2, "Failed to retrieve conversations"
        titles = [c['title'] for c in convs]
        assert "Conversation 1" in titles
        assert "Conversation 2" in titles

    def test_get_conversation_by_id(self):
        """Test retrieving specific conversation."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")

        conv = insert_conversation(user['id'], "Test Conversation")
        found_conv = get_conversation_by_id(conv['id'])
        assert found_conv is not None, "Failed to find conversation by ID"
        assert found_conv['title'] == "Test Conversation"

    def test_update_conversation(self):
        """Test updating conversation fields."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")

        conv = insert_conversation(user['id'], "Original Title")
        from utils.db import update_conversation
        updated = update_conversation(conv['id'], title="Updated Title")
        assert updated is not None
        assert updated['title'] == "Updated Title"


class TestMessageOperations:
    """Test message database operations."""

    def test_insert_message(self):
        """Test message insertion."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")
        conv = insert_conversation(user['id'], "Test")

        msg = insert_message(conv['id'], "user", "How does inheritance work?", None)
        assert msg is not None, "Failed to insert message"
        assert msg['conversation_id'] == conv['id']
        assert msg['role'] == "user"
        assert msg['content'] == "How does inheritance work?"

    def test_get_messages(self):
        """Test message retrieval."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")
        conv = insert_conversation(user['id'], "Test")

        insert_message(conv['id'], "user", "First message", None)
        insert_message(conv['id'], "assistant", "Response", None)

        messages = get_messages(conv['id'])
        assert len(messages) == 2, "Failed to retrieve messages"
        assert messages[0]['content'] == "First message"
        assert messages[1]['content'] == "Response"

    def test_get_message_by_id(self):
        """Test retrieving specific message."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")
        conv = insert_conversation(user['id'], "Test")

        msg = insert_message(conv['id'], "user", "Test message", None)
        found_msg = get_message_by_id(msg['id'])
        assert found_msg is not None, "Failed to find message by ID"
        assert found_msg['content'] == "Test message"

    def test_message_with_cited_articles(self):
        """Test message with cited articles."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")
        conv = insert_conversation(user['id'], "Test")

        cited = [{"article": "1", "text": "All men are equal"}]
        msg = insert_message(conv['id'], "assistant", "Response with citations", cited)
        assert msg is not None
        assert msg['cited_articles'] is not None


class TestSavedResponsesOperations:
    """Test saved responses database operations."""

    def test_insert_saved_response(self):
        """Test saving a response."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")
        conv = insert_conversation(user['id'], "Test")
        msg = insert_message(conv['id'], "assistant", "Test response", None)

        saved = insert_saved_response(user['id'], msg['id'], "Famiglia", ["inheritance"])
        assert saved is not None, "Failed to insert saved response"
        assert saved['user_id'] == user['id']
        assert saved['message_id'] == msg['id']
        assert saved['folder'] == "Famiglia"

    def test_get_saved_responses(self):
        """Test retrieving saved responses."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")
        conv = insert_conversation(user['id'], "Test")
        msg1 = insert_message(conv['id'], "assistant", "Response 1", None)
        msg2 = insert_message(conv['id'], "assistant", "Response 2", None)

        insert_saved_response(user['id'], msg1['id'])
        insert_saved_response(user['id'], msg2['id'])

        saved = get_saved_responses(user['id'])
        assert len(saved) >= 2, "Failed to retrieve saved responses"

    def test_get_saved_responses_by_folder(self):
        """Test retrieving saved responses by folder."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")
        conv = insert_conversation(user['id'], "Test")
        msg1 = insert_message(conv['id'], "assistant", "Response 1", None)
        msg2 = insert_message(conv['id'], "assistant", "Response 2", None)

        from utils.db import get_saved_responses_by_folder
        insert_saved_response(user['id'], msg1['id'], "Famiglia")
        insert_saved_response(user['id'], msg2['id'], "Lavoro")

        famiglia_responses = get_saved_responses_by_folder(user['id'], "Famiglia")
        assert len(famiglia_responses) >= 1
        assert all(r['folder'] == "Famiglia" for r in famiglia_responses)


class TestLegalDocumentsOperations:
    """Test legal documents database operations."""

    def test_insert_legal_document(self):
        """Test inserting a legal document."""
        doc = insert_legal_document(
            title="Costituzione",
            content="Art. 1: L'Italia è una Repubblica democratica...",
            category="Pubblica",
            document_type="Costituzione",
            source_file="constituzione.pdf"
        )
        assert doc is not None, "Failed to insert legal document"
        assert doc['title'] == "Costituzione"
        assert doc['category'] == "Pubblica"

    def test_get_legal_documents(self):
        """Test retrieving legal documents."""
        docs = get_legal_documents()
        assert isinstance(docs, list)

    def test_get_legal_documents_by_category(self):
        """Test retrieving documents filtered by category."""
        insert_legal_document(
            title="Test Doc",
            content="Test content",
            category="TestCat",
            document_type="Test"
        )

        docs = get_legal_documents(category="TestCat")
        assert isinstance(docs, list)
        # Documents with TestCat should be present if any exist
        if docs:
            assert all(d['category'] == "TestCat" for d in docs)

    def test_search_legal_documents(self):
        """Test searching legal documents."""
        insert_legal_document(
            title="Codice Civile Art. 1",
            content="First article about property",
            category="Civile",
            document_type="Codice"
        )

        results = search_legal_documents("Codice")
        assert isinstance(results, list)

    def test_get_legal_document_by_id(self):
        """Test retrieving specific document."""
        doc = insert_legal_document(
            title="Test Document",
            content="Test content",
            category="Test",
            document_type="Test"
        )

        found = get_legal_document_by_id(doc['id'])
        assert found is not None
        assert found['title'] == "Test Document"


class TestAnalysisRequestsOperations:
    """Test analysis requests database operations."""

    def test_insert_analysis_request(self):
        """Test creating an analysis request."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")

        request = insert_analysis_request(
            user['id'],
            "This is a legal document to analyze",
            "document.pdf",
            "detailed"
        )
        assert request is not None, "Failed to insert analysis request"
        assert request['user_id'] == user['id']
        assert request['analysis_type'] == "detailed"

    def test_get_analysis_requests(self):
        """Test retrieving analysis requests."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")

        insert_analysis_request(user['id'], "Doc 1", "file1.pdf", "quick")
        insert_analysis_request(user['id'], "Doc 2", "file2.pdf", "detailed")

        requests = get_analysis_requests(user['id'])
        assert len(requests) >= 2, "Failed to retrieve analysis requests"

    def test_get_analysis_request_by_id(self):
        """Test retrieving specific analysis request."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")

        request = insert_analysis_request(
            user['id'],
            "Test document",
            "test.pdf",
            "quick"
        )
        found = get_analysis_request_by_id(request['id'])
        assert found is not None
        assert found['document_filename'] == "test.pdf"

    def test_update_analysis_request(self):
        """Test updating analysis request."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")

        request = insert_analysis_request(
            user['id'],
            "Test document",
            "test.pdf",
            "quick"
        )
        from utils.db import update_analysis_request
        updated = update_analysis_request(request['id'], analysis_type="detailed")
        assert updated is not None
        assert updated['analysis_type'] == "detailed"


class TestQuizProgressOperations:
    """Test quiz progress database operations."""

    def test_insert_quiz_progress(self):
        """Test recording quiz completion."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")

        progress = insert_quiz_progress(user['id'], "quiz-001", 85)
        assert progress is not None, "Failed to insert quiz progress"
        assert progress['user_id'] == user['id']
        assert progress['score'] == 85

    def test_get_quiz_progress(self):
        """Test retrieving quiz progress."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")

        insert_quiz_progress(user['id'], "quiz-001", 80)
        insert_quiz_progress(user['id'], "quiz-002", 90)

        progress = get_quiz_progress(user['id'])
        assert len(progress) >= 2, "Failed to retrieve quiz progress"

    def test_get_quiz_progress_by_id(self):
        """Test retrieving specific quiz progress."""
        email = f"test-{datetime.now().timestamp()}@test.com"
        user = insert_user(email, "hashed_password")

        insert_quiz_progress(user['id'], "quiz-001", 75)
        from utils.db import get_quiz_progress_by_id
        progress = get_quiz_progress_by_id("quiz-001", user['id'])
        assert progress is not None
        assert progress['score'] == 75
