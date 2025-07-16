/*
  # Create RPC Functions

  1. Helper Functions
    - `exec_sql` - For executing dynamic SQL (admin only)
    - `get_user_stats` - Get user statistics
    - `get_admin_stats` - Get admin dashboard statistics

  2. Security
    - Only admins can execute dynamic SQL
    - Users can only access their own statistics
*/

-- Function to execute SQL (for admin use only)
CREATE OR REPLACE FUNCTION exec_sql(sql text)
RETURNS void
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
BEGIN
  -- Check if user is admin
  IF NOT EXISTS (
    SELECT 1 FROM users 
    WHERE id = auth.uid() 
    AND role = 'admin'
  ) THEN
    RAISE EXCEPTION 'Access denied. Admin privileges required.';
  END IF;
  
  -- Execute the SQL
  EXECUTE sql;
END;
$$;

-- Function to get user statistics
CREATE OR REPLACE FUNCTION get_user_stats(user_uuid uuid)
RETURNS json
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
DECLARE
  result json;
BEGIN
  -- Check if user can access these stats
  IF auth.uid() != user_uuid AND NOT EXISTS (
    SELECT 1 FROM users 
    WHERE id = auth.uid() 
    AND role = 'admin'
  ) THEN
    RAISE EXCEPTION 'Access denied.';
  END IF;
  
  SELECT json_build_object(
    'total_attempts', COALESCE(COUNT(qa.id), 0),
    'average_score', COALESCE(AVG(qa.score), 0),
    'total_time_spent', COALESCE(SUM(qa.time_spent), 0),
    'completed_quizzes', COALESCE(COUNT(DISTINCT qa.quiz_id), 0)
  ) INTO result
  FROM quiz_attempts qa
  WHERE qa.user_id = user_uuid;
  
  RETURN result;
END;
$$;

-- Function to get admin statistics
CREATE OR REPLACE FUNCTION get_admin_stats()
RETURNS json
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
DECLARE
  result json;
BEGIN
  -- Check if user is admin
  IF NOT EXISTS (
    SELECT 1 FROM users 
    WHERE id = auth.uid() 
    AND role = 'admin'
  ) THEN
    RAISE EXCEPTION 'Access denied. Admin privileges required.';
  END IF;
  
  SELECT json_build_object(
    'total_users', (SELECT COUNT(*) FROM users),
    'total_papers', (SELECT COUNT(*) FROM papers),
    'total_quizzes', (SELECT COUNT(*) FROM quizzes),
    'total_attempts', (SELECT COUNT(*) FROM quiz_attempts),
    'average_score', (SELECT COALESCE(AVG(score), 0) FROM quiz_attempts),
    'active_users', (
      SELECT COUNT(DISTINCT user_id) 
      FROM quiz_attempts 
      WHERE completed_at > now() - interval '7 days'
    )
  ) INTO result;
  
  RETURN result;
END;
$$;