import React, { useState } from 'react'
import axios from 'axios'

const LoginPage = ({ onLogin }) => {
  const [formData, setFormData] = useState({
    username: '',
    password: '',
    role: 'teacher'
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  // Demo users for POC
  const demoUsers = {
    teacher: [
      { username: 'teacher1', password: 'demo', name: 'Alice Johnson' },
      { username: 'teacher2', password: 'demo', name: 'Bob Smith' }
    ],
    student: [
      { username: 'student1', password: 'demo', name: 'Charlie Brown', chat_id: '5757551007' },
      { username: 'student2', password: 'demo', name: 'Diana Wilson', chat_id: '987654321' }
    ],
    admin: [
      { username: 'admin', password: 'demo', name: 'System Admin' }
    ]
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')

    try {
      // Use the login API
      const response = await axios.post('/api/login', {
        username: formData.username,
        password: formData.password,
        role: formData.role
      })

      if (response.data.authenticated) {
        const userData = {
          id: response.data.id,
          name: response.data.name,
          role: formData.role,
          chat_id: response.data.chat_id || null,
          email_verified: response.data.email_verified || false
        }
        
        // Store in localStorage for persistence
        localStorage.setItem('telegram_poc_user', JSON.stringify(userData))
        
        onLogin(userData)
      } else {
        setError('Invalid credentials. Please check your username and password.')
      }
    } catch (err) {
      if (err.response && err.response.status === 401) {
        setError('Invalid credentials. Please check your username and password.')
      } else {
        setError('Login failed. Please try again.')
      }
    }

    setLoading(false)
  }

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    })
  }

  return (
    <div className="login-container">
      <div className="login-card">
        <div className="login-header">
          <h1>Telegram POC</h1>
          <p>Student-Teacher Messaging Platform</p>
        </div>

        <form onSubmit={handleSubmit} className="login-form">
          {error && (
            <div style={{ color: '#f44336', background: '#ffebee', padding: '0.75rem', borderRadius: '4px', fontSize: '0.9rem' }}>
              {error}
            </div>
          )}

          <div className="form-group">
            <label htmlFor="role">Role</label>
            <select
              id="role"
              name="role"
              value={formData.role}
              onChange={handleChange}
              required
            >
              <option value="teacher">Teacher</option>
              <option value="student">Student</option>
              <option value="admin">Admin</option>
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="username">Username</label>
            <input
              id="username"
              type="text"
              name="username"
              value={formData.username}
              onChange={handleChange}
              placeholder="Enter username"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              placeholder="Enter password"
              required
            />
          </div>

          <button type="submit" className="login-btn" disabled={loading}>
            {loading ? 'Logging in...' : 'Login'}
          </button>
        </form>

        <div style={{ marginTop: '2rem', padding: '1rem', background: '#f5f5f5', borderRadius: '8px' }}>
          <h3 style={{ margin: '0 0 1rem 0', fontSize: '1rem', color: '#333' }}>Demo Accounts:</h3>
          <div style={{ fontSize: '0.9rem', color: '#666', lineHeight: '1.5' }}>
            <strong>Teachers:</strong> teacher1/demo, teacher2/demo<br/>
            <strong>Students:</strong> student1/demo, student2/demo<br/>
            <strong>Admin:</strong> admin/demo<br/>
            <strong>Email Students:</strong> Use verified email address with password "demo"
          </div>
        </div>
      </div>
    </div>
  )
}

export default LoginPage