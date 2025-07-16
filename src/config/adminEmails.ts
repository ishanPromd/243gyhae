// Admin-approved email addresses
export const ADMIN_APPROVED_EMAILS = [
  'ishanstc123@gmail.com', // Primary admin
  // Add more approved Gmail addresses here
  // 'example@gmail.com',
  // 'another@gmail.com',
];

// Check if email is approved for access
export const isEmailApproved = (email: string): boolean => {
  return ADMIN_APPROVED_EMAILS.includes(email.toLowerCase());
};

// Get admin role for approved emails
export const getAdminRole = (email: string): 'admin' | 'user' => {
  const adminEmail = import.meta.env.VITE_ADMIN_EMAIL || 'ishanstc123@gmail.com';
  return email.toLowerCase() === adminEmail.toLowerCase() ? 'admin' : 'user';
};

// Add new approved email (admin only)
export const addApprovedEmail = (email: string): boolean => {
  if (!email || !email.includes('@')) {
    return false;
  }
  
  const normalizedEmail = email.toLowerCase().trim();
  if (!ADMIN_APPROVED_EMAILS.includes(normalizedEmail)) {
    ADMIN_APPROVED_EMAILS.push(normalizedEmail);
    return true;
  }
  return false;
};

// Remove approved email (admin only)
export const removeApprovedEmail = (email: string): boolean => {
  const normalizedEmail = email.toLowerCase().trim();
  const adminEmail = import.meta.env.VITE_ADMIN_EMAIL || 'ishanstc123@gmail.com';
  
  // Prevent removing the primary admin email
  if (normalizedEmail === adminEmail.toLowerCase()) {
    return false;
  }
  
  const index = ADMIN_APPROVED_EMAILS.indexOf(normalizedEmail);
  if (index > -1) {
    ADMIN_APPROVED_EMAILS.splice(index, 1);
    return true;
  }
  return false;
};

// Get all approved emails
export const getAllApprovedEmails = (): string[] => {
  return [...ADMIN_APPROVED_EMAILS];
}; 