import React, { useState, useEffect, useRef } from 'react'
import axios from 'axios'
import io from 'socket.io-client'

const StudentDashboard = ({ user, onLogout }) => {
  const [messages, setMessages] = useState([])
  const [newMessage, setNewMessage] = useState('')
  const [loading, setLoading] = useState(false)
  const [sending, setSending] = useState(false)
  const [teacher, setTeacher] = useState(null)
  const messagesEndRef = useRef(null)
  const socketRef = useRef(null)

  useEffect(() => {
    loadMessages()
    
    // Initialize socket connection for real-time updates
    socketRef.current = io('http://localhost:5100')
    
    socketRef.current.on('new_message', (data) => {
      if (data.chat_id === user.chat_id) {
        setMessages(prev => [...prev, data.message])
      }
    })

    return () => {
      if (socketRef.current) {
        socketRef.current.disconnect()
      }
    }
  }, [])

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  const loadMessages = async () => {
    setLoading(true)
    try {
      // For demo purposes, use the student's chat_id to get messages
      const response = await axios.get(`/api/teacher/teacher1/messages/${user.chat_id}`)
      setMessages(response.data.messages || [])
      setTeacher('teacher1') // For demo, assume teacher1
    } catch (error) {
      console.error('Error loading messages:', error)
      setMessages([])
    }
    setLoading(false)
  }

  const sendMessage = async () => {
    if (!newMessage.trim() || sending) return

    setSending(true)
    try {
      // Simulate sending message through Telegram bot
      // In real implementation, this would go through Telegram API
      const messageData = {
        sender: 'student',
        text: newMessage.trim(),
        ts: Math.floor(Date.now() / 1000)
      }

      // Add to local messages immediately for better UX
      setMessages(prev => [...prev, messageData])

      // Send to backend (simulating Telegram webhook)
      await axios.post('/api/webhook', {
        message: {
          message_id: Date.now(),
          from: {
            id: parseInt(user.chat_id),
            first_name: user.name,
            username: user.id
          },
          chat: {
            id: parseInt(user.chat_id),
            type: 'private'
          },
          date: Math.floor(Date.now() / 1000),
          text: newMessage.trim()
        }
      })

      setNewMessage('')
    } catch (error) {
      console.error('Error sending message:', error)
      // Remove message from local state if sending failed
      setMessages(prev => prev.slice(0, -1))
      alert('Failed to send message. Please try again.')
    }
    setSending(false)
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const formatTime = (timestamp) => {
    return new Date(timestamp * 1000).toLocaleTimeString([], {
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <div className="dashboard-title">
          <h1>Student Portal</h1>
          <span className="text-muted">Chat with your teacher</span>
        </div>
        <div className="user-info">
          <span className="user-badge">👨‍🎓 {user.name}</span>
          <button onClick={onLogout} className="logout-btn">
            Logout
          </button>
        </div>
      </div>

      <div className="dashboard-content">
        <div className="chat-panel" style={{ width: '100%' }}>
          <div className="chat-header">
            <div>
              <h3>Teacher Chat</h3>
              <div style={{ fontSize: '0.9rem', color: '#666' }}>
                {teacher ? `Connected to ${teacher}` : 'Connecting...'}
              </div>
            </div>
            <div className="online-status"></div>
          </div>

          <div className="chat-messages">
            {loading ? (
              <div style={{ textAlign: 'center', padding: '2rem', color: '#666' }}>
                Loading messages...
              </div>
            ) : messages.length === 0 ? (
              <div style={{ textAlign: 'center', padding: '2rem', color: '#666' }}>
                <h3>Welcome to the Student Portal!</h3>
                <p>Start a conversation with your teacher by sending a message below.</p>
                <div style={{ 
                  marginTop: '2rem', 
                  padding: '1rem', 
                  background: '#f0f8ff', 
                  borderRadius: '8px',
                  maxWidth: '400px',
                  margin: '2rem auto 0'
                }}>
                  <p><strong>How to use:</strong></p>
                  <ul style={{ textAlign: 'left', fontSize: '0.9rem' }}>
                    <li>Type your message in the box below</li>
                    <li>Press Enter or click Send</li>
                    <li>Your teacher will see your message instantly</li>
                    <li>Teacher replies will appear here in real-time</li>
                  </ul>
                </div>
              </div>
            ) : (
              messages.map((message, index) => (
                <div
                  key={index}
                  className={`message ${message.sender.startsWith('teacher:') ? 'received' : 'sent'}`}
                >
                  <div className="message-bubble">
                    {message.text}
                  </div>
                  <div className="message-time">
                    {formatTime(message.ts)}
                  </div>
                </div>
              ))
            )}
            <div ref={messagesEndRef} />
          </div>

          <div className="chat-input">
            <input
              type="text"
              className="message-input"
              placeholder="Type your message to the teacher..."
              value={newMessage}
              onChange={(e) => setNewMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              disabled={sending}
            />
            <button
              className="send-btn"
              onClick={sendMessage}
              disabled={!newMessage.trim() || sending}
            >
              {sending ? 'Sending...' : 'Send'}
            </button>
          </div>
        </div>
      </div>

      {/* Info Panel */}
      <div style={{
        position: 'fixed',
        bottom: '20px',
        right: '20px',
        background: 'white',
        padding: '1rem',
        borderRadius: '8px',
        boxShadow: '0 4px 12px rgba(0, 0, 0, 0.1)',
        maxWidth: '300px',
        fontSize: '0.9rem'
      }}>
        <strong>💡 For Learning Platform Integration:</strong>
        <ul style={{ margin: '0.5rem 0', paddingLeft: '1.2rem' }}>
          <li>Messages sync with course content</li>
          <li>Teacher notifications in real-time</li>
          <li>Assignment-specific discussions</li>
          <li>Integrated with student progress</li>
        </ul>
      </div>
    </div>
  )
}

export default StudentDashboard