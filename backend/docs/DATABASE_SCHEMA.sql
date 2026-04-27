-- Avvocato Bot Database Schema
-- This is the complete PostgreSQL schema for Supabase
-- Run this SQL in the Supabase SQL Editor to set up the database

-- Users & Subscriptions
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT now(),
  updated_at TIMESTAMP DEFAULT now(),
  subscription_tier VARCHAR(20) DEFAULT 'free',
  subscription_start DATE,
  subscription_end DATE,
  remaining_free_questions INT DEFAULT 8,
  last_monthly_reset DATE DEFAULT CURRENT_DATE
);

-- Conversations
CREATE TABLE conversations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  title TEXT,
  created_at TIMESTAMP DEFAULT now(),
  updated_at TIMESTAMP DEFAULT now()
);

-- Messages
CREATE TABLE messages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
  role VARCHAR(20) NOT NULL,
  content TEXT NOT NULL,
  cited_articles JSONB,
  embedding_id VARCHAR(255),
  created_at TIMESTAMP DEFAULT now()
);

-- Saved Responses
CREATE TABLE saved_responses (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  message_id UUID NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
  folder TEXT DEFAULT 'Senza categoria',
  tags TEXT[] DEFAULT ARRAY[]::TEXT[],
  created_at TIMESTAMP DEFAULT now(),
  exported_as_pdf BOOLEAN DEFAULT FALSE
);

-- Legal Documents
CREATE TABLE legal_documents (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title TEXT NOT NULL,
  content TEXT NOT NULL,
  category VARCHAR(50),
  document_type VARCHAR(50),
  embedding_id VARCHAR(255),
  source_file TEXT,
  indexed_at TIMESTAMP DEFAULT now(),
  last_updated TIMESTAMP DEFAULT now()
);

-- Analysis Requests
CREATE TABLE analysis_requests (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  document_content TEXT,
  document_filename TEXT,
  analysis_type VARCHAR(20),
  result_pdf BYTEA,
  created_at TIMESTAMP DEFAULT now()
);

-- Quiz Progress
CREATE TABLE quiz_progress (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  quiz_id VARCHAR(100),
  score INT,
  completed_at TIMESTAMP DEFAULT now()
);

-- Indexes for performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_messages_conversation ON messages(conversation_id);
CREATE INDEX idx_saved_responses_user ON saved_responses(user_id);
CREATE INDEX idx_legal_documents_category ON legal_documents(category);
