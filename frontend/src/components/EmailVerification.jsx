import { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';

export default function EmailVerification() {
  const [searchParams] = useSearchParams();
  const [verificationStatus, setVerificationStatus] = useState('verifying');
  const [message, setMessage] = useState('');
  const [studentInfo, setStudentInfo] = useState(null);

  const token = searchParams.get('token');

  useEffect(() => {
    if (token) {
      verifyEmail();
    } else {
      setVerificationStatus('error');
      setMessage('No verification token provided');
    }
  }, [token]);

  const verifyEmail = async () => {
    try {
      const response = await fetch('/api/verify-email', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ token }),
      });

      const data = await response.json();

      if (response.ok) {
        setVerificationStatus('success');
        setMessage(data.message);
        setStudentInfo(data.student);
      } else {
        setVerificationStatus('error');
        setMessage(data.error || 'Verification failed');
      }
    } catch (error) {
      setVerificationStatus('error');
      setMessage('Network error during verification');
    }
  };

  const getStatusIcon = () => {
    switch (verificationStatus) {
      case 'verifying':
        return '⏳';
      case 'success':
        return '✅';
      case 'error':
        return '❌';
      default:
        return '❓';
    }
  };

  const getStatusColor = () => {
    switch (verificationStatus) {
      case 'verifying':
        return 'text-blue-600';
      case 'success':
        return 'text-green-600';
      case 'error':
        return 'text-red-600';
      default:
        return 'text-gray-600';
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col justify-center py-12 sm:px-6 lg:px-8">
      <div className="sm:mx-auto sm:w-full sm:max-w-md">
        <div className="text-center">
          <span className="text-6xl mb-4 block">{getStatusIcon()}</span>
          <h2 className="mt-6 text-center text-3xl font-extrabold text-gray-900">
            Email Verification
          </h2>
        </div>
      </div>

      <div className="mt-8 sm:mx-auto sm:w-full sm:max-w-md">
        <div className="bg-white py-8 px-4 shadow sm:rounded-lg sm:px-10">
          <div className="text-center">
            <h3 className={`text-lg font-medium ${getStatusColor()}`}>
              {verificationStatus === 'verifying' && 'Verifying your email...'}
              {verificationStatus === 'success' && 'Email Verified Successfully!'}
              {verificationStatus === 'error' && 'Verification Failed'}
            </h3>
            
            <p className="mt-4 text-sm text-gray-600">
              {message}
            </p>

            {studentInfo && verificationStatus === 'success' && (
              <div className="mt-6 bg-green-50 border border-green-200 rounded-md p-4">
                <h4 className="text-sm font-medium text-green-800 mb-2">
                  Your Account Details:
                </h4>
                <div className="text-sm text-green-700 space-y-1">
                  <p><strong>Email:</strong> {studentInfo.email}</p>
                  <p><strong>Assigned Teacher:</strong> {studentInfo.teacher_id}</p>
                  {studentInfo.chat_id && (
                    <p><strong>Telegram Chat ID:</strong> {studentInfo.chat_id}</p>
                  )}
                </div>
              </div>
            )}

            {verificationStatus === 'success' && (
              <div className="mt-6 space-y-4">
                <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
                  <h4 className="text-sm font-medium text-blue-800 mb-2">
                    Next Steps:
                  </h4>
                  <ul className="text-sm text-blue-700 list-disc list-inside space-y-1">
                    <li>Find our Telegram bot and send /start to begin messaging</li>
                    <li>Access your student dashboard to view conversations</li>
                    <li>Connect with your teacher for personalized learning</li>
                  </ul>
                </div>
                
                <div className="flex flex-col sm:flex-row gap-4">
                  <a
                    href="/login"
                    className="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                  >
                    Go to Dashboard
                  </a>
                  <a
                    href="/"
                    className="w-full flex justify-center py-2 px-4 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                  >
                    Back to Home
                  </a>
                </div>
              </div>
            )}

            {verificationStatus === 'error' && (
              <div className="mt-6">
                <a
                  href="/"
                  className="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                >
                  Back to Home
                </a>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}