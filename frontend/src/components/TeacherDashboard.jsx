import React, { useState, useEffect, useRef } from 'react'
import axios from 'axios'
import io from 'socket.io-client'

const TeacherDashboard = ({ user, onLogout }) => {
  const [students, setStudents] = useState([])
  const [selectedStudent, setSelectedStudent] = useState(null)
  const [messages, setMessages] = useState([])
  const [newMessage, setNewMessage] = useState('')
  const [loading, setLoading] = useState(false)
  const [sending, setSending] = useState(false)
  const [emailStudents, setEmailStudents] = useState([])
  const [showAddStudent, setShowAddStudent] = useState(false)
  const [newStudentEmail, setNewStudentEmail] = useState('')
  const [emailSending, setEmailSending] = useState(false)
  const messagesEndRef = useRef(null)
  const socketRef = useRef(null)

  useEffect(() => {
    loadStudents()
    loadEmailStudents()
    
    // Initialize socket connection for real-time updates
    socketRef.current = io('http://localhost:5100')
    
    socketRef.current.on('new_message', (data) => {
      if (selectedStudent && data.chat_id === selectedStudent.chat_id) {
        setMessages(prev => [...prev, data.message])
      }
      // Update student list to reflect new message
      loadStudents()
    })

    return () => {
      if (socketRef.current) {
        socketRef.current.disconnect()
      }
    }
  }, [])

  useEffect(() => {
    if (selectedStudent) {
      loadMessages(selectedStudent.chat_id)
    }
  }, [selectedStudent])

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  const loadStudents = async () => {
    try {
      const response = await axios.get(`/api/teacher/${user.id}/students`)
      setStudents(response.data.students || [])
    } catch (error) {
      console.error('Error loading students:', error)
    }
  }

  const loadEmailStudents = async () => {
    try {
      const response = await axios.get(`/api/teacher/${user.id}/email-students`)
      setEmailStudents(response.data.students || [])
    } catch (error) {
      console.error('Error loading email students:', error)
    }
  }

  const addStudentByEmail = async (e) => {
    e.preventDefault()
    if (!newStudentEmail.trim() || emailSending) return

    setEmailSending(true)
    try {
      const response = await axios.post(`/api/teacher/${user.id}/add-student`, {
        email: newStudentEmail.trim(),
        teacher_name: user.name || `Teacher ${user.id}`
      })

      if (response.data.status === 'email_sent') {
        alert('Verification email sent successfully!')
        setNewStudentEmail('')
        setShowAddStudent(false)
        loadEmailStudents() // Refresh email students list
      }
    } catch (error) {
      console.error('Error adding student:', error)
      if (error.response?.data?.error) {
        alert(`Error: ${error.response.data.error}`)
      } else {
        alert('Failed to send verification email. Please try again.')
      }
    }
    setEmailSending(false)
  }

  const loadMessages = async (chatId) => {
    setLoading(true)
    try {
      const response = await axios.get(`/api/teacher/${user.id}/messages/${chatId}`)
      setMessages(response.data.messages || [])
    } catch (error) {
      console.error('Error loading messages:', error)
      setMessages([])
    }
    setLoading(false)
  }

  const sendMessage = async () => {
    if (!newMessage.trim() || !selectedStudent || sending) return

    setSending(true)
    try {
      const response = await axios.post(`/api/teacher/${user.id}/reply`, {
        chat_id: selectedStudent.chat_id,
        text: newMessage.trim()
      })

      if (response.data.status === 'sent') {
        const messageData = {
          sender: `teacher:${user.id}`,
          text: newMessage.trim(),
          ts: Math.floor(Date.now() / 1000)
        }
        setMessages(prev => [...prev, messageData])
        setNewMessage('')
        loadStudents() // Refresh student list
      }
    } catch (error) {
      console.error('Error sending message:', error)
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

  const formatLastMessage = (message) => {
    if (!message) return 'No messages yet'
    const prefix = message.sender.startsWith('teacher:') ? 'You: ' : ''
    return prefix + message.text
  }

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <div className="dashboard-title">
          <h1>Teacher Dashboard</h1>
          <span className="text-muted">({students.length} students)</span>
        </div>
        <div className="user-info">
          <span className="user-badge">👨‍🏫 {user.name}</span>
          <button onClick={onLogout} className="logout-btn">
            Logout
          </button>
        </div>
      </div>

      <div className="dashboard-content">
        {/* Students Panel */}
        <div className="students-panel">
          <div className="students-header">
            <h2>Your Students</h2>
            <p className="text-muted">Click to start conversation</p>
          </div>
          <div className="students-list">
            {students.length === 0 ? (
              <div style={{ padding: '2rem', textAlign: 'center', color: '#666' }}>
                <p>No students assigned yet.</p>
                <p style={{ fontSize: '0.9rem', marginTop: '0.5rem' }}>
                  Students will appear here when they message your bot.
                </p>
              </div>
            ) : (
              students.map(student => (
                <div
                  key={student.chat_id}
                  className={`student-item ${selectedStudent?.chat_id === student.chat_id ? 'active' : ''}`}
                  onClick={() => setSelectedStudent(student)}
                >
                  <div className="student-name">
                    Student {student.chat_id}
                    {student.message_count > 0 && (
                      <span className="unread-count">{student.message_count}</span>
                    )}
                  </div>
                  <div className="student-last-message">
                    {formatLastMessage(student.last_message)}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Email Students Panel */}
        <div className="students-panel">
          <div className="students-header">
            <h2>Students by Email</h2>
            <button 
              onClick={() => setShowAddStudent(!showAddStudent)}
              className="add-student-btn"
            >
              + Add Student
            </button>
          </div>
          
          {showAddStudent && (
            <div className="add-student-form">
              <form onSubmit={addStudentByEmail}>
                <input
                  type="email"
                  placeholder="Enter student's email address"
                  value={newStudentEmail}
                  onChange={(e) => setNewStudentEmail(e.target.value)}
                  disabled={emailSending}
                  required
                />
                <button 
                  type="submit" 
                  disabled={emailSending || !newStudentEmail.trim()}
                  className="send-email-btn"
                >
                  {emailSending ? 'Sending...' : 'Send Invitation'}
                </button>
              </form>
            </div>
          )}

          <div className="email-students-list">
            {emailStudents.length === 0 ? (
              <div style={{ padding: '1rem', textAlign: 'center', color: '#666', fontSize: '0.9rem' }}>
                <p>No students added by email yet.</p>
                <p>Click "Add Student" to invite students via email.</p>
              </div>
            ) : (
              emailStudents.map((student, index) => (
                <div
                  key={index}
                  className="email-student-item"
                >
                  <div className="email-student-info">
                    <div className="student-email">{student.email}</div>
                    <div className="student-status">
                      {student.verified ? (
                        <span className="verified">✅ Verified</span>
                      ) : (
                        <span className="pending">⏳ Pending verification</span>
                      )}
                    </div>
                    {student.chat_id && (
                      <div className="telegram-connected">
                        📱 Connected to Telegram
                      </div>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Chat Panel */}
        <div className="chat-panel">
          {selectedStudent ? (
            <>
              <div className="chat-header">
                <div>
                  <h3>Student {selectedStudent.chat_id}</h3>
                  <div style={{ fontSize: '0.9rem', color: '#666' }}>
                    {selectedStudent.message_count} messages
                  </div>
                </div>
                <div className="online-status offline-status"></div>
              </div>

              <div className="chat-messages">
                {loading ? (
                  <div style={{ textAlign: 'center', padding: '2rem', color: '#666' }}>
                    Loading messages...
                  </div>
                ) : messages.length === 0 ? (
                  <div style={{ textAlign: 'center', padding: '2rem', color: '#666' }}>
                    No messages yet. Start the conversation!
                  </div>
                ) : (
                  messages.map((message, index) => (
                    <div
                      key={index}
                      className={`message ${message.sender.startsWith('teacher:') ? 'sent' : 'received'}`}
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
                  placeholder="Type your message..."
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
            </>
          ) : (
            <div style={{ 
              display: 'flex', 
              alignItems: 'center', 
              justifyContent: 'center', 
              height: '100%',
              flexDirection: 'column',
              color: '#666'
            }}>
              <h3>Welcome, {user.name}!</h3>
              <p>Select a student from the left panel to start messaging.</p>
              <div style={{ 
                marginTop: '2rem', 
                padding: '1rem', 
                background: '#f0f8ff', 
                borderRadius: '8px',
                maxWidth: '400px',
                textAlign: 'center'
              }}>
                <p><strong>How to test:</strong></p>
                <ol style={{ textAlign: 'left', fontSize: '0.9rem' }}>
                  <li>Find your bot @ace1itbot in Telegram</li>
                  <li>Send a message to the bot</li>
                  <li>The student will appear in your list</li>
                  <li>Click to start conversation</li>
                </ol>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default TeacherDashboard