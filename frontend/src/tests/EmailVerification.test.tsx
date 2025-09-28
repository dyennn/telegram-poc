// Tests for EmailVerification React component

import React from 'react';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import axios from 'axios';
import EmailVerification from '../components/EmailVerification';

// Mock axios
jest.mock('axios');
const mockedAxios = axios as jest.Mocked<typeof axios>;

// Mock react-router-dom
const mockNavigate = jest.fn();
jest.mock('react-router-dom', () => ({
  ...jest.requireActual('react-router-dom'),
  useParams: () => ({ token: 'test_token_123' }),
  useNavigate: () => mockNavigate,
}));

describe('EmailVerification Component', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  const renderWithRouter = (component: React.ReactElement) => {
    return render(<BrowserRouter>{component}</BrowserRouter>);
  };

  test('renders loading state initially', () => {
    renderWithRouter(<EmailVerification />);
    expect(screen.getByText('Verifying your email...')).toBeInTheDocument();
  });

  test('displays success message on successful verification', async () => {
    mockedAxios.post.mockResolvedValueOnce({
      data: { status: 'success', message: 'Email verified successfully!' }
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Email Verified Successfully!')).toBeInTheDocument();
      expect(screen.getByText('Your email has been verified. You can now access the learning platform.')).toBeInTheDocument();
    });

    expect(mockedAxios.post).toHaveBeenCalledWith('http://localhost:5000/verify-email', {
      token: 'test_token_123'
    });
  });

  test('displays error message on verification failure', async () => {
    mockedAxios.post.mockRejectedValueOnce({
      response: { data: { status: 'error', message: 'Invalid verification token' } }
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Verification Failed')).toBeInTheDocument();
      expect(screen.getByText('Invalid verification token')).toBeInTheDocument();
    });
  });

  test('displays generic error message on network error', async () => {
    mockedAxios.post.mockRejectedValueOnce(new Error('Network Error'));

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Verification Failed')).toBeInTheDocument();
      expect(screen.getByText('An error occurred during verification. Please try again.')).toBeInTheDocument();
    });
  });

  test('redirects to login page when continue button is clicked', async () => {
    mockedAxios.post.mockResolvedValueOnce({
      data: { status: 'success', message: 'Email verified successfully!' }
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Email Verified Successfully!')).toBeInTheDocument();
    });

    const continueButton = screen.getByText('Continue to Login');
    fireEvent.click(continueButton);

    expect(mockNavigate).toHaveBeenCalledWith('/');
  });

  test('allows retry on error', async () => {
    // First call fails
    mockedAxios.post.mockRejectedValueOnce({
      response: { data: { status: 'error', message: 'Server error' } }
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Verification Failed')).toBeInTheDocument();
    });

    // Second call succeeds
    mockedAxios.post.mockResolvedValueOnce({
      data: { status: 'success', message: 'Email verified successfully!' }
    });

    const retryButton = screen.getByText('Try Again');
    fireEvent.click(retryButton);

    await waitFor(() => {
      expect(screen.getByText('Email Verified Successfully!')).toBeInTheDocument();
    });

    expect(mockedAxios.post).toHaveBeenCalledTimes(2);
  });

  test('handles missing token parameter', () => {
    // Mock useParams to return no token
    jest.mocked(require('react-router-dom').useParams).mockReturnValue({});

    renderWithRouter(<EmailVerification />);

    expect(screen.getByText('Verification Failed')).toBeInTheDocument();
    expect(screen.getByText('No verification token provided.')).toBeInTheDocument();
  });

  test('shows loading spinner during verification', () => {
    // Mock a delayed response
    mockedAxios.post.mockImplementation(() => new Promise(resolve => {
      setTimeout(() => resolve({ data: { status: 'success' } }), 1000);
    }));

    renderWithRouter(<EmailVerification />);

    expect(screen.getByText('Verifying your email...')).toBeInTheDocument();
    expect(screen.getByRole('status')).toBeInTheDocument(); // Loading spinner
  });

  test('applies correct CSS classes for styling', async () => {
    mockedAxios.post.mockResolvedValueOnce({
      data: { status: 'success', message: 'Email verified successfully!' }
    });

    const { container } = renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Email Verified Successfully!')).toBeInTheDocument();
    });

    expect(container.querySelector('.email-verification')).toBeInTheDocument();
    expect(container.querySelector('.success')).toBeInTheDocument();
  });

  test('handles server response without message field', async () => {
    mockedAxios.post.mockResolvedValueOnce({
      data: { status: 'success' }
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Email Verified Successfully!')).toBeInTheDocument();
      expect(screen.getByText('Your email has been verified. You can now access the learning platform.')).toBeInTheDocument();
    });
  });

  test('maintains accessibility standards', async () => {
    mockedAxios.post.mockResolvedValueOnce({
      data: { status: 'success', message: 'Email verified successfully!' }
    });

    renderWithRouter(<EmailVerification />);

    await waitFor(() => {
      expect(screen.getByText('Email Verified Successfully!')).toBeInTheDocument();
    });

    // Check for proper heading structure
    expect(screen.getByRole('heading', { level: 2 })).toBeInTheDocument();
    
    // Check for button accessibility
    const button = screen.getByRole('button', { name: 'Continue to Login' });
    expect(button).toBeInTheDocument();
  });
});