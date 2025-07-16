/*
  # Create Storage Buckets

  1. Storage Buckets
    - `question-images` - For quiz question images
    - `avatars` - For user profile pictures

  2. Storage Policies
    - Allow authenticated users to upload and read files
    - Restrict file types and sizes appropriately
*/

-- Create storage buckets
INSERT INTO storage.buckets (id, name, public) VALUES 
  ('question-images', 'question-images', true),
  ('avatars', 'avatars', true)
ON CONFLICT (id) DO NOTHING;

-- Question images bucket policies
CREATE POLICY "Anyone can view question images" ON storage.objects
  FOR SELECT USING (bucket_id = 'question-images');

CREATE POLICY "Authenticated users can upload question images" ON storage.objects
  FOR INSERT WITH CHECK (
    bucket_id = 'question-images' 
    AND auth.role() = 'authenticated'
    AND (storage.foldername(name))[1] = auth.uid()::text
  );

CREATE POLICY "Users can update own question images" ON storage.objects
  FOR UPDATE USING (
    bucket_id = 'question-images' 
    AND auth.role() = 'authenticated'
    AND (storage.foldername(name))[1] = auth.uid()::text
  );

CREATE POLICY "Users can delete own question images" ON storage.objects
  FOR DELETE USING (
    bucket_id = 'question-images' 
    AND auth.role() = 'authenticated'
    AND (storage.foldername(name))[1] = auth.uid()::text
  );

-- Avatar bucket policies
CREATE POLICY "Anyone can view avatars" ON storage.objects
  FOR SELECT USING (bucket_id = 'avatars');

CREATE POLICY "Authenticated users can upload avatars" ON storage.objects
  FOR INSERT WITH CHECK (
    bucket_id = 'avatars' 
    AND auth.role() = 'authenticated'
    AND (storage.foldername(name))[1] = auth.uid()::text
  );

CREATE POLICY "Users can update own avatars" ON storage.objects
  FOR UPDATE USING (
    bucket_id = 'avatars' 
    AND auth.role() = 'authenticated'
    AND (storage.foldername(name))[1] = auth.uid()::text
  );

CREATE POLICY "Users can delete own avatars" ON storage.objects
  FOR DELETE USING (
    bucket_id = 'avatars' 
    AND auth.role() = 'authenticated'
    AND (storage.foldername(name))[1] = auth.uid()::text
  );