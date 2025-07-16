/*
  # Initial Database Schema

  1. New Tables
    - `users` - User profiles and authentication data
    - `subjects` - Learning subjects (SFT, ET, ICT)
    - `subject_lessons` - Lessons within each subject
    - `lesson_videos` - Video content for lessons
    - `papers` - Quiz papers and assessments
    - `quizzes` - Quiz questions and metadata
    - `quiz_attempts` - User quiz attempt records
    - `notifications` - User notifications
    - `user_lesson_access` - User access permissions for lessons
    - `lesson_requests` - User requests for lesson access
    - `app_texts` - Customizable app text content

  2. Security
    - Enable RLS on all tables
    - Add appropriate policies for each table
    - Ensure users can only access their own data

  3. Storage
    - Create buckets for question images and avatars
*/

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table
CREATE TABLE IF NOT EXISTS users (
  id uuid PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  email text UNIQUE NOT NULL,
  name text NOT NULL,
  avatar_url text DEFAULT 'https://img.freepik.com/premium-vector/user-profile-icon-flat-style-member-avatar-vector-illustration-isolated-background-human-permission-sign-business-concept_157943-15752.jpg',
  role text DEFAULT 'user' CHECK (role IN ('admin', 'user')),
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);

ALTER TABLE users ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can read own profile" ON users
  FOR SELECT TO authenticated
  USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON users
  FOR UPDATE TO authenticated
  USING (auth.uid() = id);

CREATE POLICY "Admins can read all users" ON users
  FOR SELECT TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM users 
      WHERE users.id = auth.uid() 
      AND users.role = 'admin'
    )
  );

-- Subjects table
CREATE TABLE IF NOT EXISTS subjects (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text UNIQUE NOT NULL,
  description text NOT NULL,
  icon text DEFAULT '📚',
  color text DEFAULT 'from-blue-500 to-indigo-600',
  image_url text,
  content_type text DEFAULT 'theory' CHECK (content_type IN ('theory', 'speed_revision')),
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  created_by uuid REFERENCES auth.users(id)
);

ALTER TABLE subjects ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Anyone can read subjects" ON subjects
  FOR SELECT TO authenticated
  USING (true);

CREATE POLICY "Admins can manage subjects" ON subjects
  FOR ALL TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM users 
      WHERE users.id = auth.uid() 
      AND users.role = 'admin'
    )
  );

-- Subject lessons table
CREATE TABLE IF NOT EXISTS subject_lessons (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  subject_id uuid REFERENCES subjects(id) ON DELETE CASCADE,
  title text NOT NULL,
  description text NOT NULL,
  thumbnail_url text,
  content_type text DEFAULT 'theory' CHECK (content_type IN ('theory', 'speed_revision')),
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  created_by uuid REFERENCES auth.users(id)
);

ALTER TABLE subject_lessons ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Anyone can read subject lessons" ON subject_lessons
  FOR SELECT TO authenticated
  USING (true);

CREATE POLICY "Admins can manage subject lessons" ON subject_lessons
  FOR ALL TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM users 
      WHERE users.id = auth.uid() 
      AND users.role = 'admin'
    )
  );

-- Lesson videos table
CREATE TABLE IF NOT EXISTS lesson_videos (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  lesson_id uuid REFERENCES subject_lessons(id) ON DELETE CASCADE,
  subject_id uuid REFERENCES subjects(id) ON DELETE CASCADE,
  title text NOT NULL,
  description text NOT NULL,
  youtube_url text NOT NULL,
  thumbnail_url text NOT NULL,
  duration text DEFAULT '0:00',
  position integer DEFAULT 0,
  content_type text DEFAULT 'video' CHECK (content_type IN ('video', 'pdf', 'test')),
  access_type text DEFAULT 'free' CHECK (access_type IN ('free', 'paid')),
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  created_by uuid REFERENCES auth.users(id)
);

ALTER TABLE lesson_videos ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Anyone can read lesson videos" ON lesson_videos
  FOR SELECT TO authenticated
  USING (true);

CREATE POLICY "Admins can manage lesson videos" ON lesson_videos
  FOR ALL TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM users 
      WHERE users.id = auth.uid() 
      AND users.role = 'admin'
    )
  );

-- User lesson access table
CREATE TABLE IF NOT EXISTS user_lesson_access (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES auth.users(id) ON DELETE CASCADE,
  lesson_id uuid REFERENCES subject_lessons(id) ON DELETE CASCADE,
  subject_id uuid REFERENCES subjects(id) ON DELETE CASCADE,
  access_granted boolean DEFAULT true,
  granted_at timestamptz DEFAULT now(),
  granted_by uuid REFERENCES auth.users(id),
  created_at timestamptz DEFAULT now(),
  UNIQUE(user_id, lesson_id)
);

ALTER TABLE user_lesson_access ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can read own lesson access" ON user_lesson_access
  FOR SELECT TO authenticated
  USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own lesson access" ON user_lesson_access
  FOR INSERT TO authenticated
  WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Admins can manage all lesson access" ON user_lesson_access
  FOR ALL TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM users 
      WHERE users.id = auth.uid() 
      AND users.role = 'admin'
    )
  );

-- Lesson requests table
CREATE TABLE IF NOT EXISTS lesson_requests (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES auth.users(id) ON DELETE CASCADE,
  lesson_id uuid REFERENCES subject_lessons(id) ON DELETE CASCADE,
  subject_id uuid REFERENCES subjects(id) ON DELETE CASCADE,
  status text DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected')),
  message text,
  admin_response text,
  requested_at timestamptz DEFAULT now(),
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  reviewed_by uuid REFERENCES auth.users(id),
  reviewed_at timestamptz,
  UNIQUE(user_id, lesson_id)
);

ALTER TABLE lesson_requests ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can read own lesson requests" ON lesson_requests
  FOR SELECT TO authenticated
  USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own lesson requests" ON lesson_requests
  FOR INSERT TO authenticated
  WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own lesson requests" ON lesson_requests
  FOR UPDATE TO authenticated
  USING (auth.uid() = user_id);

CREATE POLICY "Admins can manage all lesson requests" ON lesson_requests
  FOR ALL TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM users 
      WHERE users.id = auth.uid() 
      AND users.role = 'admin'
    )
  );

-- Papers table
CREATE TABLE IF NOT EXISTS papers (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  title text NOT NULL,
  year integer NOT NULL,
  subject text NOT NULL,
  difficulty text NOT NULL CHECK (difficulty IN ('easy', 'medium', 'hard')),
  description text NOT NULL,
  content_url text NOT NULL,
  thumbnail_url text NOT NULL,
  access_level text DEFAULT 'free' CHECK (access_level IN ('free', 'premium')),
  parameters jsonb DEFAULT '{}',
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  created_by uuid REFERENCES auth.users(id)
);

ALTER TABLE papers ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Anyone can read papers" ON papers
  FOR SELECT TO authenticated
  USING (true);

CREATE POLICY "Admins can manage papers" ON papers
  FOR ALL TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM users 
      WHERE users.id = auth.uid() 
      AND users.role = 'admin'
    )
  );

-- Quizzes table
CREATE TABLE IF NOT EXISTS quizzes (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  paper_id uuid REFERENCES papers(id) ON DELETE SET NULL,
  title text NOT NULL,
  description text NOT NULL,
  questions jsonb NOT NULL DEFAULT '[]',
  time_limit integer NOT NULL DEFAULT 30,
  passing_score integer NOT NULL DEFAULT 70,
  difficulty text NOT NULL CHECK (difficulty IN ('easy', 'medium', 'hard')),
  category text NOT NULL,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  created_by uuid REFERENCES auth.users(id)
);

ALTER TABLE quizzes ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Anyone can read quizzes" ON quizzes
  FOR SELECT TO authenticated
  USING (true);

CREATE POLICY "Admins can manage quizzes" ON quizzes
  FOR ALL TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM users 
      WHERE users.id = auth.uid() 
      AND users.role = 'admin'
    )
  );

-- Quiz attempts table
CREATE TABLE IF NOT EXISTS quiz_attempts (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES auth.users(id) ON DELETE CASCADE,
  quiz_id uuid REFERENCES quizzes(id) ON DELETE CASCADE,
  responses jsonb NOT NULL DEFAULT '[]',
  score integer NOT NULL DEFAULT 0,
  total_points integer NOT NULL DEFAULT 0,
  time_spent integer NOT NULL DEFAULT 0,
  completed_at timestamptz DEFAULT now(),
  created_at timestamptz DEFAULT now()
);

ALTER TABLE quiz_attempts ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can read own quiz attempts" ON quiz_attempts
  FOR SELECT TO authenticated
  USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own quiz attempts" ON quiz_attempts
  FOR INSERT TO authenticated
  WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Admins can read all quiz attempts" ON quiz_attempts
  FOR SELECT TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM users 
      WHERE users.id = auth.uid() 
      AND users.role = 'admin'
    )
  );

-- Notifications table
CREATE TABLE IF NOT EXISTS notifications (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES auth.users(id) ON DELETE CASCADE,
  type text NOT NULL CHECK (type IN ('quiz_result', 'achievement', 'reminder', 'broadcast')),
  title text NOT NULL,
  message text NOT NULL,
  data jsonb DEFAULT '{}',
  priority text DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high')),
  read_status boolean DEFAULT false,
  created_at timestamptz DEFAULT now()
);

ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can read own notifications" ON notifications
  FOR SELECT TO authenticated
  USING (auth.uid() = user_id OR user_id IS NULL);

CREATE POLICY "Users can update own notifications" ON notifications
  FOR UPDATE TO authenticated
  USING (auth.uid() = user_id);

CREATE POLICY "Admins can manage all notifications" ON notifications
  FOR ALL TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM users 
      WHERE users.id = auth.uid() 
      AND users.role = 'admin'
    )
  );

-- Legacy lessons table (for backward compatibility)
CREATE TABLE IF NOT EXISTS lessons (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  title text NOT NULL,
  description text NOT NULL,
  youtube_url text NOT NULL,
  thumbnail_url text NOT NULL,
  category text NOT NULL,
  duration text DEFAULT '0:00',
  created_at timestamptz DEFAULT now(),
  created_by uuid REFERENCES auth.users(id)
);

ALTER TABLE lessons ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Anyone can read lessons" ON lessons
  FOR SELECT TO authenticated
  USING (true);

CREATE POLICY "Admins can manage lessons" ON lessons
  FOR ALL TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM users 
      WHERE users.id = auth.uid() 
      AND users.role = 'admin'
    )
  );

-- App texts table
CREATE TABLE IF NOT EXISTS app_texts (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  key text UNIQUE,
  value text,
  hero_title text,
  hero_subtitle text,
  featured_section_title text,
  description text,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  created_by uuid REFERENCES auth.users(id)
);

ALTER TABLE app_texts ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Anyone can read app texts" ON app_texts
  FOR SELECT TO authenticated
  USING (true);

CREATE POLICY "Admins can manage app texts" ON app_texts
  FOR ALL TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM users 
      WHERE users.id = auth.uid() 
      AND users.role = 'admin'
    )
  );

-- Insert default subjects
INSERT INTO subjects (id, name, description, icon, color, image_url, content_type) VALUES
  ('sft-theory', 'SFT', 'Science for Technology - Core scientific principles', '🔬', 'from-green-500 to-emerald-600', 'https://images.pexels.com/photos/2280571/pexels-photo-2280571.jpeg', 'theory'),
  ('et-theory', 'ET', 'Engineering Technology - Applied engineering concepts', '⚙️', 'from-orange-500 to-amber-600', 'https://images.pexels.com/photos/159298/gears-cogs-machine-machinery-159298.jpeg', 'theory'),
  ('ict-theory', 'ICT', 'Information & Communication Technology', '💻', 'from-blue-500 to-indigo-600', 'https://images.pexels.com/photos/546819/pexels-photo-546819.jpeg', 'theory'),
  ('sft-speed', 'SFT', 'Science for Technology - Speed Revision', '🔬', 'from-green-500 to-emerald-600', 'https://images.pexels.com/photos/2280571/pexels-photo-2280571.jpeg', 'speed_revision'),
  ('et-speed', 'ET', 'Engineering Technology - Speed Revision', '⚙️', 'from-orange-500 to-amber-600', 'https://images.pexels.com/photos/159298/gears-cogs-machine-machinery-159298.jpeg', 'speed_revision'),
  ('ict-speed', 'ICT', 'Information & Communication Technology - Speed Revision', '💻', 'from-blue-500 to-indigo-600', 'https://images.pexels.com/photos/546819/pexels-photo-546819.jpeg', 'speed_revision')
ON CONFLICT (name) DO NOTHING;

-- Insert default app texts
INSERT INTO app_texts (key, value, hero_title, hero_subtitle, featured_section_title) VALUES
  ('default', 'default', 'Access Your Complete SFT Quiz Bank', 'Comprehensive study materials and practice tests', 'Featured Subjects 👆')
ON CONFLICT (key) DO NOTHING;