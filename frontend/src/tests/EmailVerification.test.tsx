// Tests for EmailVerification React component

import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { describe, it, expect, beforeEach, vi } from 'vitest';
import EmailVerification from '../components/EmailVerification';

// Mock fetch
const mockFetch = vi.fn();
global.fetch = mockFetch;

// Mock react-router-dom
const mockSearchParams = new URLSearchParams();
vi.mock('react-router-dom', () => ({
  BrowserRouter: ({ children }: { children: React.ReactNode }) => React.createElement('div', null, children),
  useSearchParams: () => [mockSearchParams],
}));

describe('EmailVerification Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockSearchParams.delete('token');
  });

  const renderWithRouter = (component: React.ReactElement) => {
    return render(component);
  };

  it('renders loading state initially', () => {
    mockSearchParams.set('token', 'test_token_123');
    renderWithRouter(<EmailVerification />);
    expect(screen.getByText('Verifying your email...')).toBeInTheDocument();
  });

  it('displays success message on successful verification', async () => {
    mockSearchParams.set('token', 'test_token_123');
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        message: 'Email verified successfully!',
        student: {
          email: 'student@example.com',
          teacher_id: 'teacher123',
          chat_id: 'chat123'
        }
      })
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Email Verified Successfully!')).toBeInTheDocument();
      expect(screen.getByText('Email verified successfully!')).toBeInTheDocument();
    });

    expect(mockFetch).toHaveBeenCalledWith('/api/verify-email', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ token: 'test_token_123' }),
    });
  });

  it('displays error message on verification failure', async () => {
    mockSearchParams.set('token', 'test_token_123');
    mockFetch.mockResolvedValueOnce({
      ok: false,
      json: async () => ({ error: 'Invalid verification token' })
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Verification Failed')).toBeInTheDocument();
      expect(screen.getByText('Invalid verification token')).toBeInTheDocument();
    });
  });

  it('displays generic error message on network error', async () => {
    mockSearchParams.set('token', 'test_token_123');
    mockFetch.mockRejectedValueOnce(new Error('Network Error'));

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Verification Failed')).toBeInTheDocument();
      expect(screen.getByText('Network error during verification')).toBeInTheDocument();
    });
  });

  it('redirects to dashboard when go to dashboard button is clicked', async () => {
    mockSearchParams.set('token', 'test_token_123');
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        message: 'Email verified successfully!',
        student: {
          email: 'student@example.com',
          teacher_id: 'teacher123'
        }
      })
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Email Verified Successfully!')).toBeInTheDocument();
    });

    const dashboardButton = screen.getByText('Go to Dashboard');
    expect(dashboardButton).toHaveAttribute('href', '/login');
  });

  it('shows back to home button on success', async () => {
    mockSearchParams.set('token', 'test_token_123');
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        message: 'Email verified successfully!',
        student: {
          email: 'student@example.com',
          teacher_id: 'teacher123'
        }
      })
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Email Verified Successfully!')).toBeInTheDocument();
    });

    const homeButton = screen.getByText('Back to Home');
    expect(homeButton).toHaveAttribute('href', '/');
  });

  it('shows back to home button on error', async () => {
    mockSearchParams.set('token', 'test_token_123');
    mockFetch.mockResolvedValueOnce({
      ok: false,
      json: async () => ({ error: 'Invalid token' })
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Verification Failed')).toBeInTheDocument();
    });

    const homeButton = screen.getByText('Back to Home');
    expect(homeButton).toHaveAttribute('href', '/');
  });

  it('handles missing token parameter', () => {
    // No token set in search params
    renderWithRouter(<EmailVerification />);

    expect(screen.getByText('Verification Failed')).toBeInTheDocument();
    expect(screen.getByText('No verification token provided')).toBeInTheDocument();
  });

  it('shows loading spinner during verification', () => {
    mockSearchParams.set('token', 'test_token_123');
    // Mock a delayed response
    mockFetch.mockImplementation(() => new Promise(resolve => {
      setTimeout(() => resolve({
        ok: true,
        json: async () => ({ message: 'Success' })
      }), 100);
    }));

    renderWithRouter(<EmailVerification />);

    expect(screen.getByText('Verifying your email...')).toBeInTheDocument();
  });

  it('displays student info on successful verification', async () => {
    mockSearchParams.set('token', 'test_token_123');
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        message: 'Email verified successfully!',
        student: {
          email: 'student@example.com',
          teacher_id: 'teacher123',
          chat_id: 'chat123'
        }
      })
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Your Account Details:')).toBeInTheDocument();
      expect(screen.getByText('student@example.com')).toBeInTheDocument();
      expect(screen.getByText('teacher123')).toBeInTheDocument();
      expect(screen.getByText('chat123')).toBeInTheDocument();
    });
  });

  it('displays next steps on successful verification', async () => {
    mockSearchParams.set('token', 'test_token_123');
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        message: 'Email verified successfully!',
        student: {
          email: 'student@example.com',
          teacher_id: 'teacher123'
        }
      })
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Next Steps:')).toBeInTheDocument();
      expect(screen.getByText('Find our Telegram bot and send /start to begin messaging')).toBeInTheDocument();
      expect(screen.getByText('Access your student dashboard to view conversations')).toBeInTheDocument();
      expect(screen.getByText('Connect with your teacher for personalized learning')).toBeInTheDocument();
    });
  });

  it('handles server response without student info', async () => {
    mockSearchParams.set('token', 'test_token_123');
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        message: 'Email verified successfully!'
      })
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Email Verified Successfully!')).toBeInTheDocument();
      expect(screen.queryByText('Your Account Details:')).not.toBeInTheDocument();
    });
  });

  it('maintains accessibility standards', async () => {
    mockSearchParams.set('token', 'test_token_123');
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        message: 'Email verified successfully!',
        student: {
          email: 'student@example.com',
          teacher_id: 'teacher123'
        }
      })
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Email Verified Successfully!')).toBeInTheDocument();
    });

    // Check for proper heading structure
    expect(screen.getByRole('heading', { level: 2 })).toBeInTheDocument();

    // Check for link accessibility
    const dashboardLink = screen.getByRole('link', { name: 'Go to Dashboard' });
    expect(dashboardLink).toBeInTheDocument();
    expect(dashboardLink).toHaveAttribute('href', '/login');
  });
});
