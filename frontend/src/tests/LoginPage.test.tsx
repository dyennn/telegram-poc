// Tests for LoginPage React component

import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, it, expect, beforeEach, vi } from 'vitest';
import LoginPage from '../components/LoginPage';

// Mock axios
vi.mock('axios', () => ({
  default: {
    post: vi.fn()
  }
}));

// Get the mocked axios
const mockedAxios = vi.mocked(await import('axios')).default;
const mockPost = mockedAxios.post as any;

describe('LoginPage Component', () => {
  const mockOnLogin = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
    localStorage.clear();
  });

  const renderLoginPage = () => {
    return render(<LoginPage onLogin={mockOnLogin} />);
  };

  it('renders login form with all required fields', () => {
    renderLoginPage();

    expect(screen.getByText('Telegram POC')).toBeInTheDocument();
    expect(screen.getByText('Student-Teacher Messaging Platform')).toBeInTheDocument();
    expect(screen.getByLabelText('Role')).toBeInTheDocument();
    expect(screen.getByLabelText('Username')).toBeInTheDocument();
    expect(screen.getByLabelText('Password')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Login' })).toBeInTheDocument();
  });

  it('displays demo accounts information', () => {
    renderLoginPage();

    expect(screen.getByText('Demo Accounts:')).toBeInTheDocument();
    expect(screen.getByText('Teachers:')).toBeInTheDocument();
    expect(screen.getByText((content, element) => 
      content.includes('teacher1/demo') && content.includes('teacher2/demo')
    )).toBeInTheDocument();
    expect(screen.getByText('Students:')).toBeInTheDocument();
    expect(screen.getByText((content, element) => 
      content.includes('student1/demo') && content.includes('student2/demo')
    )).toBeInTheDocument();
    expect(screen.getByText('Admin:')).toBeInTheDocument();
    expect(screen.getByText((content, element) => 
      content.includes('admin/demo')
    )).toBeInTheDocument();
    expect(screen.getByText('Email Students:')).toBeInTheDocument();
    expect(screen.getByText((content, element) => 
      content.includes('Use verified email address with password "demo"')
    )).toBeInTheDocument();
  });

  it('successfully logs in with demo teacher credentials', async () => {
    mockPost.mockResolvedValueOnce({
      data: {
        id: 'teacher1',
        name: 'Alice Johnson',
        role: 'teacher',
        authenticated: true
      }
    });

    renderLoginPage();

    fireEvent.change(screen.getByLabelText('Username'), { target: { value: 'teacher1' } });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'demo' } });
    fireEvent.click(screen.getByRole('button', { name: 'Login' }));

    await waitFor(() => {
      expect(mockPost).toHaveBeenCalledWith('/api/login', {
        username: 'teacher1',
        password: 'demo',
        role: 'teacher'
      });
      expect(mockOnLogin).toHaveBeenCalledWith({
        id: 'teacher1',
        name: 'Alice Johnson',
        role: 'teacher',
        chat_id: null,
        email_verified: false
      });
      expect(localStorage.getItem('telegram_poc_user')).toBe(
        JSON.stringify({
          id: 'teacher1',
          name: 'Alice Johnson',
          role: 'teacher',
          chat_id: null,
          email_verified: false
        })
      );
    });
  });

  it('successfully logs in with verified email student', async () => {
    mockPost.mockResolvedValueOnce({
      data: {
        id: 'student@example.com',
        name: 'student',
        role: 'student',
        chat_id: '123456789',
        email_verified: true,
        authenticated: true
      }
    });

    renderLoginPage();

    // Change role to student first
    fireEvent.change(screen.getByLabelText('Role'), { target: { value: 'student' } });
    fireEvent.change(screen.getByLabelText('Username'), { target: { value: 'student@example.com' } });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'demo' } });
    fireEvent.click(screen.getByRole('button', { name: 'Login' }));

    await waitFor(() => {
      expect(mockPost).toHaveBeenCalledWith('/api/login', {
        username: 'student@example.com',
        password: 'demo',
        role: 'student'
      });
      expect(mockOnLogin).toHaveBeenCalledWith({
        id: 'student@example.com',
        name: 'student',
        role: 'student',
        chat_id: '123456789',
        email_verified: true
      });
    });
  });

  it('shows error message for invalid credentials', async () => {
    mockPost.mockRejectedValueOnce({
      response: { status: 401 }
    });

    renderLoginPage();

    fireEvent.change(screen.getByLabelText('Username'), { target: { value: 'invalid' } });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'wrong' } });
    fireEvent.click(screen.getByRole('button', { name: 'Login' }));

    await waitFor(() => {
      expect(screen.getByText('Invalid credentials. Please check your username and password.')).toBeInTheDocument();
    });
  });

  it('shows generic error message for network errors', async () => {
    mockPost.mockRejectedValueOnce(new Error('Network error'));

    renderLoginPage();

    fireEvent.change(screen.getByLabelText('Username'), { target: { value: 'teacher1' } });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'demo' } });
    fireEvent.click(screen.getByRole('button', { name: 'Login' }));

    await waitFor(() => {
      expect(screen.getByText('Login failed. Please try again.')).toBeInTheDocument();
    });
  });

  it('disables login button while loading', async () => {
    // Mock a delayed response
    mockPost.mockImplementation(() => new Promise(resolve => {
      setTimeout(() => resolve({
        data: { authenticated: true, id: 'teacher1', name: 'Test' }
      }), 100);
    }));

    renderLoginPage();

    fireEvent.change(screen.getByLabelText('Username'), { target: { value: 'teacher1' } });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'demo' } });

    const loginButton = screen.getByRole('button', { name: 'Login' });
    fireEvent.click(loginButton);

    expect(screen.getByRole('button', { name: 'Logging in...' })).toBeDisabled();

    await waitFor(() => {
      expect(screen.getByRole('button', { name: 'Login' })).not.toBeDisabled();
    });
  });

  it('updates form data when inputs change', () => {
    renderLoginPage();

    const usernameInput = screen.getByLabelText('Username');
    const passwordInput = screen.getByLabelText('Password');
    const roleSelect = screen.getByLabelText('Role');

    fireEvent.change(usernameInput, { target: { value: 'testuser' } });
    fireEvent.change(passwordInput, { target: { value: 'testpass' } });
    fireEvent.change(roleSelect, { target: { value: 'student' } });

    expect((usernameInput as HTMLInputElement).value).toBe('testuser');
    expect((passwordInput as HTMLInputElement).value).toBe('testpass');
    expect((roleSelect as HTMLSelectElement).value).toBe('student');
  });

  it('prevents form submission when required fields are empty', () => {
    renderLoginPage();

    const form = document.querySelector('.login-form');
    expect(form).toBeInTheDocument();
    const loginButton = screen.getByRole('button', { name: 'Login' });

    // Try to submit without filling fields
    fireEvent.click(loginButton);

    // Form should not submit (HTML5 validation)
    expect(mockPost).not.toHaveBeenCalled();
  });

  it('maintains accessibility standards', () => {
    renderLoginPage();

    // Check for proper form labels
    expect(screen.getByLabelText('Role')).toBeInTheDocument();
    expect(screen.getByLabelText('Username')).toBeInTheDocument();
    expect(screen.getByLabelText('Password')).toBeInTheDocument();

    // Check for heading structure
    expect(screen.getByRole('heading', { level: 1 })).toBeInTheDocument();

    // Check for form and button accessibility
    const form = document.querySelector('.login-form');
    expect(form).toBeInTheDocument();
    expect(screen.getByRole('button')).toBeInTheDocument();
  });
});