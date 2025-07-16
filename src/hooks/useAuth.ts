import { useState, useEffect } from 'react';
import { User as SupabaseUser } from '@supabase/supabase-js';
import { supabase } from '../lib/supabase';
import { User } from '../types';
import { isEmailApproved, getAdminRole } from '../config/adminEmails';
import toast from 'react-hot-toast';

export const useAuth = () => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const ADMIN_EMAIL = import.meta.env.VITE_ADMIN_EMAIL || 'ishanstc123@gmail.com';

  useEffect(() => {
    console.log('useAuth: Starting initialization');
    
    // Set a timeout to prevent infinite loading
    const loadingTimeout = setTimeout(() => {
      console.log('useAuth: Loading timeout reached, setting loading to false');
      setLoading(false);
    }, 10000);

    // Get initial session
    const getInitialSession = async () => {
      try {
        console.log('useAuth: Getting initial session');
        
        const { data: { session }, error } = await supabase.auth.getSession();
        
        if (error) {
          console.error('Error getting session:', error);
          clearTimeout(loadingTimeout);
          setLoading(false);
          return;
        }

        console.log('useAuth: Session found:', !!session);
        if (session?.user) {
          await fetchUserProfile(session.user);
        } else {
          setUser(null);
        }
      } catch (error) {
        console.error('Error in getInitialSession:', error);
      } finally {
        console.log('useAuth: Setting loading to false');
        clearTimeout(loadingTimeout);
        setLoading(false);
      }
    };

    getInitialSession();

    // Listen for auth changes
    const { data: { subscription } } = supabase.auth.onAuthStateChange(async (event, session) => {
      try {
        console.log('useAuth: Auth state changed:', event, !!session);
        clearTimeout(loadingTimeout);
        
        if (session?.user) {
          await fetchUserProfile(session.user);
        } else {
          setUser(null);
        }
      } catch (error) {
        console.error('Error in auth state change:', error);
      } finally {
        setLoading(false);
      }
    });

    return () => {
      subscription.unsubscribe();
      clearTimeout(loadingTimeout);
    };
  }, [ADMIN_EMAIL]);

  const fetchUserProfile = async (authUser: SupabaseUser) => {
    try {
      console.log('useAuth: Fetching user profile for:', authUser.id);
      
      // Check if email is approved for access
      if (!authUser.email || !isEmailApproved(authUser.email)) {
        console.log('useAuth: Email not approved for access:', authUser.email);
        toast.error('Access denied. Your email is not approved for this platform.');
        await supabase.auth.signOut();
        setUser(null);
        setLoading(false);
        return;
      }
      
      // Create user object from Google auth data
      const userData: User = {
        id: authUser.id,
        email: authUser.email!,
        name: authUser.user_metadata?.full_name || authUser.user_metadata?.name || authUser.email!.split('@')[0],
        avatar: authUser.user_metadata?.avatar_url || authUser.user_metadata?.picture,
        role: getAdminRole(authUser.email!),
        progress: {
          totalQuizzes: 0,
          completedQuizzes: 0,
          totalScore: 0,
          averageScore: 0,
          streak: 0,
          badgesEarned: [],
        },
        preferences: {
          notifications: true,
          difficulty: 'medium',
          subjects: [],
        },
      };

      console.log('useAuth: Setting user:', userData);
      setUser(userData);

      // Try to enhance with database data (non-blocking)
      setTimeout(async () => {
        try {
          const { data: profile, error } = await supabase
            .from('users')
            .select('*')
            .eq('id', authUser.id)
            .maybeSingle();

          if (error && error.code !== 'PGRST116') {
            console.log('useAuth: Database query error (non-critical):', error);
            await createUserProfile(authUser, userData);
            return;
          }

          if (profile) {
            console.log('useAuth: Enhanced user with database data');
            setUser(prev => prev ? { 
              ...prev, 
              name: profile.name || prev.name,
              email: profile.email || prev.email,
              role: profile.role || prev.role,
            } : userData);
          } else {
            console.log('useAuth: No profile found, creating one');
            await createUserProfile(authUser, userData);
          }
        } catch (dbError) {
          console.log('useAuth: Database enhancement failed (non-critical):', dbError);
          await createUserProfile(authUser, userData);
        }
      }, 100);

    } catch (error) {
      console.error('Error fetching user profile:', error);
      // Check email approval even in error case
      if (!authUser.email || !isEmailApproved(authUser.email)) {
        console.log('useAuth: Email not approved for access (error case):', authUser.email);
        toast.error('Access denied. Your email is not approved for this platform.');
        await supabase.auth.signOut();
        setUser(null);
        setLoading(false);
        return;
      }
      
      // Still set a basic user to prevent loading loop (only for approved emails)
      setUser({
        id: authUser.id,
        email: authUser.email!,
        name: authUser.user_metadata?.full_name || authUser.user_metadata?.name || authUser.email!.split('@')[0],
        avatar: authUser.user_metadata?.avatar_url || authUser.user_metadata?.picture,
        role: getAdminRole(authUser.email!),
        progress: {
          totalQuizzes: 0,
          completedQuizzes: 0,
          totalScore: 0,
          averageScore: 0,
          streak: 0,
          badgesEarned: [],
        },
        preferences: {
          notifications: true,
          difficulty: 'medium',
          subjects: [],
        },
      });
    }
  };

  const createUserProfile = async (authUser: SupabaseUser, userData: User) => {
    try {
      console.log('useAuth: Creating user profile in database');
      
      const { error: userError } = await supabase
        .from('users')
        .insert({
          id: authUser.id,
          email: authUser.email!,
          name: authUser.user_metadata?.full_name || authUser.user_metadata?.name || authUser.email!.split('@')[0],
          role: getAdminRole(authUser.email!),
          avatar_url: authUser.user_metadata?.avatar_url || authUser.user_metadata?.picture || 'https://img.freepik.com/premium-vector/user-profile-icon-flat-style-member-avatar-vector-illustration-isolated-background-human-permission-sign-business-concept_157943-15752.jpg',
        })
        .select()
        .single();

      if (userError && !userError.message.includes('duplicate key')) {
        console.error('Error creating user profile:', userError);
        return;
      }

      console.log('useAuth: User profile created successfully');
      
    } catch (error) {
      console.error('Error creating user profile:', error);
    }
  };

  const signOut = async () => {
    try {
      console.log('useAuth: Signing out');
      const { error } = await supabase.auth.signOut();
      if (error) {
        toast.error(error.message);
      } else {
        setUser(null);
        toast.success('Successfully signed out!');
      }
    } catch (error) {
      console.error('Sign out error:', error);
      toast.error('Error signing out');
    }
  };

  const isAdmin = user?.role === 'admin';

  console.log('useAuth: Current state - user:', !!user, 'loading:', loading, 'isAdmin:', isAdmin);

  return {
    user,
    loading,
    signOut,
    isAdmin,
  };
};