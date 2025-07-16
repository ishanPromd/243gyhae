import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Mail, Lock, User, Eye, EyeOff, AlertCircle, Clock, UserPlus, LogIn, ArrowLeft, Shield, CheckCircle, Sparkles, Zap, Star } from 'lucide-react';
import { useAuth } from '../../hooks/useAuth';
import { Button } from '../ui/Button';
import { Auth } from '@supabase/auth-ui-react';
import { ThemeSupa } from '@supabase/auth-ui-shared';
import { supabase } from '../../lib/supabase';
import { ADMIN_APPROVED_EMAILS } from '../../config/adminEmails';
import toast, { Toaster } from 'react-hot-toast';

export const AuthScreen: React.FC = () => {
  const { user, loading } = useAuth();

  // If user is already authenticated, don't show auth screen
  if (user) {
    return null;
  }

  return (
    <>
      <Toaster 
        position="top-center"
        toastOptions={{
          duration: 4000,
          style: {
            background: '#363636',
            color: '#fff',
            borderRadius: '12px',
            padding: '16px',
          },
          success: {
            iconTheme: {
              primary: '#10B981',
              secondary: '#fff',
            },
          },
          error: {
            iconTheme: {
              primary: '#EF4444',
              secondary: '#fff',
            },
          },
        }}
      />
      <div className="min-h-screen bg-white flex flex-col relative overflow-hidden">
        {/* Animated background elements */}
        <div className="absolute inset-0 overflow-hidden">
          <motion.div
            animate={{
              x: [0, 100, 0],
              y: [0, -100, 0],
              rotate: [0, 180, 360],
            }}
            transition={{
              duration: 20,
              repeat: Infinity,
              ease: "linear",
            }}
            className="absolute top-10 left-10 w-20 h-20 bg-blue-200/30 rounded-full blur-xl"
          />
          <motion.div
            animate={{
              x: [0, -150, 0],
              y: [0, 100, 0],
              rotate: [0, -180, -360],
            }}
            transition={{
              duration: 25,
              repeat: Infinity,
              ease: "linear",
            }}
            className="absolute top-1/3 right-20 w-32 h-32 bg-purple-200/30 rounded-full blur-xl"
          />
          <motion.div
            animate={{
              x: [0, 80, 0],
              y: [0, -80, 0],
              scale: [1, 1.2, 1],
            }}
            transition={{
              duration: 15,
              repeat: Infinity,
              ease: "easeInOut",
            }}
            className="absolute bottom-20 left-1/4 w-24 h-24 bg-indigo-200/30 rounded-full blur-xl"
          />
        </div>

        {/* Mobile-first design */}
        <div className="flex-1 flex flex-col justify-center px-6 py-12 max-w-md mx-auto w-full relative z-10">
          
          {/* Enhanced Illustration Section */}
          <motion.div
            initial={{ opacity: 0, y: -30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
            className="text-center mb-8"
          >
            {/* Custom illustration */}
            <div className="relative w-64 h-48 mx-auto mb-6">
              {/* Background circle with gradient */}
              <motion.div 
                animate={{ rotate: 360 }}
                transition={{ duration: 30, repeat: Infinity, ease: "linear" }}
                className="absolute inset-0 bg-gradient-to-br from-blue-100 via-indigo-100 to-purple-100 rounded-full opacity-80"
              />
              
              {/* Phone mockup */}
              <motion.div 
                initial={{ scale: 0.8, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                transition={{ delay: 0.3, duration: 0.6 }}
                className="absolute top-8 left-1/2 transform -translate-x-1/2 w-24 h-40 bg-slate-800 rounded-2xl shadow-2xl"
              >
                <div className="w-full h-full bg-white rounded-2xl m-1 p-2 flex flex-col">
                  {/* Phone screen content */}
                  <div className="flex-1 bg-gradient-to-b from-blue-50 to-white rounded-xl p-2">
                    <motion.div 
                      initial={{ width: 0 }}
                      animate={{ width: '100%' }}
                      transition={{ delay: 0.8, duration: 0.5 }}
                      className="w-full h-2 bg-gradient-to-r from-blue-500 to-purple-500 rounded mb-2"
                    />
                    <div className="space-y-1">
                      <motion.div 
                        initial={{ width: 0 }}
                        animate={{ width: '75%' }}
                        transition={{ delay: 1, duration: 0.3 }}
                        className="h-1 bg-gray-200 rounded"
                      />
                      <motion.div 
                        initial={{ width: 0 }}
                        animate={{ width: '50%' }}
                        transition={{ delay: 1.2, duration: 0.3 }}
                        className="h-1 bg-gray-200 rounded"
                      />
                    </div>
                    <motion.div 
                      initial={{ scale: 0 }}
                      animate={{ scale: 1 }}
                      transition={{ delay: 1.5, duration: 0.4, type: "spring" }}
                      className="mt-2 w-8 h-8 bg-gradient-to-r from-green-400 to-emerald-500 rounded-full mx-auto flex items-center justify-center shadow-lg"
                    >
                      <CheckCircle className="w-4 h-4 text-white" />
                    
                    </motion.div>
                  </div>
                </div>
              </motion.div>

              {/* Decorative elements */}
              <motion.div 
                initial={{ opacity: 0, rotate: -20 }}
                animate={{ opacity: 1, rotate: 12 }}
                transition={{ delay: 0.6, duration: 0.5 }}
                className="absolute top-4 right-8 w-12 h-16 bg-white rounded-lg shadow-xl transform opacity-90"
              >
                <div className="p-2">
                  <div className="w-full h-1 bg-gray-200 rounded mb-1"></div>
                  <div className="w-2/3 h-1 bg-gray-200 rounded mb-1"></div>
                  
                  <div className="w-full h-1 bg-gray-200 rounded"></div>
                </div>
              </motion.div>

              {/* Security shield */}
              <motion.div 
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ delay: 1, duration: 0.4, type: "spring" }}
                className="absolute bottom-4 left-8 w-10 h-10 bg-gradient-to-r from-blue-500 to-indigo-600 rounded-full flex items-center justify-center shadow-xl"
              >
                <Shield className="w-5 h-5 text-white" />
              </motion.div>

              {/* Floating sparkles */}
              <motion.div
                animate={{ y: [-5, 5, -5], rotate: [0, 180, 360] }}
                transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
                className="absolute top-2 left-4 text-yellow-400"
              >
                <Sparkles className="w-4 h-4" />
              </motion.div>
              <motion.div
                animate={{ y: [5, -5, 5], rotate: [360, 180, 0] }}
                transition={{ duration: 4, repeat: Infinity, ease: "easeInOut", delay: 1 }}
                className="absolute bottom-2 right-2 text-purple-400"
              >
                <Star className="w-3 h-3" />
              </motion.div>
            </div>

            <motion.h1 
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.5, duration: 0.6 }}
              className="text-2xl font-bold bg-gradient-to-r from-slate-800 via-blue-800 to-indigo-800 bg-clip-text text-transparent mb-2"
            >
              Welcome to Tecnology A/L
            </motion.h1>
            <motion.p 
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.7, duration: 0.6 }}
              className="text-slate-600 text-sm leading-relaxed mb-4"
            >
              Sign in with your approved Google account to access the premium learning platform
            </motion.p>
            
            {/* Access Notice */}
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.9, duration: 0.6 }}
              className="bg-blue-50 border border-blue-200 rounded-lg p-3 mb-4"
            >
              <div className="flex items-start space-x-2">
                <div className="w-4 h-4 bg-blue-500 rounded-full mt-0.5 flex-shrink-0"></div>
                <div>
                  <p className="text-blue-800 text-xs font-medium mb-1">Restricted Access</p>
                  <p className="text-blue-700 text-xs leading-relaxed">
                    Only pre-approved Gmail accounts can access this platform. Contact the administrator if you need access.
                  </p>
                </div>
              </div>
            </motion.div>
          </motion.div>

          {/* Enhanced Form */}
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.2 }}
            className="bg-white/90 backdrop-blur-xl rounded-3xl shadow-2xl p-6 border border-white/20 relative overflow-hidden"
          >
            {/* Form background pattern */}
            <div className="absolute inset-0 bg-gradient-to-br from-blue-50/50 to-purple-50/50 rounded-3xl"></div>
            
            <div className="relative z-10">
              <div className="text-center mb-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Sign in to continue</h3>
                <p className="text-sm text-gray-600">Use your approved Google account for secure access</p>
              </div>

              {/* Supabase Auth UI with Google */}
              <Auth
                supabaseClient={supabase}
                appearance={{
                  theme: ThemeSupa,
                  variables: {
                    default: {
                      colors: {
                        brand: '#3b82f6',
                        brandAccent: '#2563eb',
                        brandButtonText: 'white',
                        defaultButtonBackground: '#f8fafc',
                        defaultButtonBackgroundHover: '#f1f5f9',
                        defaultButtonBorder: '#e2e8f0',
                        defaultButtonText: '#334155',
                        dividerBackground: '#e2e8f0',
                        inputBackground: '#f8fafc',
                        inputBorder: '#e2e8f0',
                        inputBorderHover: '#cbd5e1',
                        inputBorderFocus: '#3b82f6',
                        inputText: '#1e293b',
                        inputLabelText: '#475569',
                        inputPlaceholder: '#94a3b8',
                        messageText: '#dc2626',
                        messageTextDanger: '#dc2626',
                        anchorTextColor: '#3b82f6',
                        anchorTextHoverColor: '#2563eb',
                      },
                      space: {
                        spaceSmall: '4px',
                        spaceMedium: '8px',
                        spaceLarge: '16px',
                        labelBottomMargin: '8px',
                        anchorBottomMargin: '4px',
                        emailInputSpacing: '4px',
                        socialAuthSpacing: '4px',
                        buttonPadding: '10px 15px',
                        inputPadding: '10px 15px',
                      },
                      fontSizes: {
                        baseBodySize: '14px',
                        baseInputSize: '14px',
                        baseLabelSize: '14px',
                        baseButtonSize: '14px',
                      },
                      fonts: {
                        bodyFontFamily: `ui-sans-serif, system-ui, -apple-system, Blink MacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans", sans-serif`,
                        buttonFontFamily: `ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans", sans-serif`,
                        inputFontFamily: `ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans", sans-serif`,
                        labelFontFamily: `ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans", sans-serif`,
                      },
                      borderWidths: {
                        buttonBorderWidth: '1px',
                        inputBorderWidth: '1px',
                      },
                      radii: {
                        borderRadiusButton: '8px',
                        buttonBorderRadius: '8px',
                        inputBorderRadius: '8px',
                      
                      },
                    },
                  },
                  className: {
                    anchor: 'text-blue-600 hover:text-blue-700 font-medium',
                    button: 'rounded-lg font-medium transition-all duration-200 hover:shadow-md',
                    container: 'space-y-4',
                    divider: 'my-4',
                    input:  'rounded-lg transition-all duration-200 focus:ring-2 focus:ring-blue-500 focus:border-transparent',
                    label: 'font-medium text-gray-700',
                    loader: 'animate-spin',
                    message: 'text-sm',
                  },
                }}
                providers={['google']}
                onlyThirdPartyProviders={true}
                
                redirectTo={`${window.location.origin}/home`}
                localization={{
                  variables: {
                    sign_in: {
                      social_provider_text: 'Continue with {{provider}}',
                    },
                  },
                }}
              />
            </div>
          </motion.div>
        </div>
      </div>
    </>
  );
};