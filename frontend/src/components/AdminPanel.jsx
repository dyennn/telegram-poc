import React, { useState, useEffect } from 'react'
import axios from 'axios'

const AdminPanel = ({ user, onLogout }) => {
  const [stats, setStats] = useState({
    totalStudents: 0,
    totalTeachers: 0,
    totalMessages: 0,
    activeConversations: 0
  })
  const [students, setStudents] = useState([])
  const [teachers, setTeachers] = useState([])
  const [assignments, setAssignments] = useState([])
  const [loading, setLoading] = useState(false)
  const [selectedTab, setSelectedTab] = useState('overview')

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    setLoading(true)
    try {
      await Promise.all([
        loadStudents(),
        loadTeachers(),
        loadAssignments()
      ])
      calculateStats()
    } catch (error) {
      console.error('Error loading admin data:', error)
    }
    setLoading(false)
  }

  const loadStudents = async () => {
    try {
      const response = await axios.get('/api/students')
      setStudents(response.data.students || [])
    } catch (error) {
      console.error('Error loading students:', error)
    }
  }

  const loadTeachers = async () => {
    // For demo, use predefined teachers
    const demoTeachers = [
      { id: 'teacher1', name: 'Alice Johnson', students: 0, active: true },
      { id: 'teacher2', name: 'Bob Smith', students: 0, active: true }
    ]
    setTeachers(demoTeachers)
  }

  const loadAssignments = async () => {
    // Calculate assignments from students data
    const assignmentsList = students.map(student => ({
      studentId: student.chat_id,
      teacherId: student.assigned_teacher || 'unassigned',
      messageCount: student.message_count,
      lastMessage: student.last_message
    }))
    setAssignments(assignmentsList)
  }

  const calculateStats = () => {
    const activeConversations = students.filter(s => s.message_count > 0).length
    const totalMessages = students.reduce((sum, s) => sum + s.message_count, 0)
    
    setStats({
      totalStudents: students.length,
      totalTeachers: teachers.length,
      totalMessages,
      activeConversations
    })
  }

  const reassignStudent = async (studentChatId, newTeacherId) => {
    try {
      await axios.post(`/api/teacher/${newTeacherId}/assign`, {
        chat_id: studentChatId
      })
      loadData() // Refresh data
      alert('Student reassigned successfully!')
    } catch (error) {
      console.error('Error reassigning student:', error)
      alert('Failed to reassign student.')
    }
  }

  const formatTime = (timestamp) => {
    if (!timestamp) return 'Never'
    return new Date(timestamp * 1000).toLocaleString()
  }

  if (loading) {
    return (
      <div className="dashboard">
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
          Loading admin data...
        </div>
      </div>
    )
  }

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <div className="dashboard-title">
          <h1>Admin Panel</h1>
          <span className="text-muted">System Management</span>
        </div>
        <div className="user-info">
          <span className="user-badge">👨‍💼 {user.name}</span>
          <button onClick={onLogout} className="logout-btn">
            Logout
          </button>
        </div>
      </div>

      <div className="admin-content">
        {/* Stats Overview */}
        <div className="stats-grid">
          <div className="stat-card">
            <span className="stat-number">{stats.totalStudents}</span>
            <span className="stat-label">Total Students</span>
          </div>
          <div className="stat-card">
            <span className="stat-number">{stats.totalTeachers}</span>
            <span className="stat-label">Total Teachers</span>
          </div>
          <div className="stat-card">
            <span className="stat-number">{stats.totalMessages}</span>
            <span className="stat-label">Total Messages</span>
          </div>
          <div className="stat-card">
            <span className="stat-number">{stats.activeConversations}</span>
            <span className="stat-label">Active Conversations</span>
          </div>
        </div>

        {/* Tab Navigation */}
        <div style={{ marginBottom: '2rem', borderBottom: '1px solid #e1e1e1' }}>
          {['overview', 'students', 'teachers', 'assignments'].map(tab => (
            <button
              key={tab}
              onClick={() => setSelectedTab(tab)}
              style={{
                padding: '1rem 2rem',
                background: selectedTab === tab ? '#2196f3' : 'transparent',
                color: selectedTab === tab ? 'white' : '#333',
                border: 'none',
                borderBottom: selectedTab === tab ? '2px solid #2196f3' : 'none',
                cursor: 'pointer',
                textTransform: 'capitalize',
                marginRight: '1rem'
              }}
            >
              {tab}
            </button>
          ))}
        </div>

        {/* Tab Content */}
        {selectedTab === 'overview' && (
          <div className="admin-section">
            <h2>System Overview</h2>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
              <div>
                <h3>Recent Activity</h3>
                <div style={{ background: '#f8f9fa', padding: '1rem', borderRadius: '8px' }}>
                  {students.slice(0, 5).map(student => (
                    <div key={student.chat_id} style={{ 
                      padding: '0.5rem 0', 
                      borderBottom: '1px solid #e1e1e1' 
                    }}>
                      <strong>Student {student.chat_id}</strong>
                      <div style={{ fontSize: '0.9rem', color: '#666' }}>
                        {student.message_count} messages • {student.assigned_teacher || 'Unassigned'}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
              <div>
                <h3>Teacher Load</h3>
                <div style={{ background: '#f8f9fa', padding: '1rem', borderRadius: '8px' }}>
                  {teachers.map(teacher => {
                    const studentCount = students.filter(s => s.assigned_teacher === teacher.id).length
                    return (
                      <div key={teacher.id} style={{ 
                        padding: '0.5rem 0', 
                        borderBottom: '1px solid #e1e1e1' 
                      }}>
                        <strong>{teacher.name}</strong>
                        <div style={{ fontSize: '0.9rem', color: '#666' }}>
                          {studentCount} students assigned
                        </div>
                      </div>
                    )
                  })}
                </div>
              </div>
            </div>
          </div>
        )}

        {selectedTab === 'students' && (
          <div className="admin-section">
            <h2>Student Management</h2>
            <table className="table">
              <thead>
                <tr>
                  <th>Chat ID</th>
                  <th>Assigned Teacher</th>
                  <th>Messages</th>
                  <th>Last Message</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {students.map(student => (
                  <tr key={student.chat_id}>
                    <td>{student.chat_id}</td>
                    <td>
                      <select
                        value={student.assigned_teacher || ''}
                        onChange={(e) => reassignStudent(student.chat_id, e.target.value)}
                        style={{ padding: '0.25rem', borderRadius: '4px', border: '1px solid #ddd' }}
                      >
                        <option value="">Unassigned</option>
                        {teachers.map(teacher => (
                          <option key={teacher.id} value={teacher.id}>
                            {teacher.name}
                          </option>
                        ))}
                      </select>
                    </td>
                    <td>{student.message_count}</td>
                    <td style={{ maxWidth: '200px', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                      {student.last_message ? student.last_message.text : 'No messages'}
                    </td>
                    <td>
                      <button
                        onClick={() => {
                          // View messages functionality
                          alert(`Viewing messages for student ${student.chat_id}`)
                        }}
                        style={{ 
                          padding: '0.25rem 0.5rem', 
                          background: '#2196f3', 
                          color: 'white', 
                          border: 'none', 
                          borderRadius: '4px',
                          cursor: 'pointer'
                        }}
                      >
                        View
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {selectedTab === 'teachers' && (
          <div className="admin-section">
            <h2>Teacher Management</h2>
            <table className="table">
              <thead>
                <tr>
                  <th>Teacher ID</th>
                  <th>Name</th>
                  <th>Assigned Students</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {teachers.map(teacher => {
                  const assignedStudents = students.filter(s => s.assigned_teacher === teacher.id)
                  return (
                    <tr key={teacher.id}>
                      <td>{teacher.id}</td>
                      <td>{teacher.name}</td>
                      <td>{assignedStudents.length}</td>
                      <td>
                        <span style={{ 
                          color: teacher.active ? '#4caf50' : '#f44336',
                          fontWeight: 'bold'
                        }}>
                          {teacher.active ? 'Active' : 'Inactive'}
                        </span>
                      </td>
                      <td>
                        <button
                          onClick={() => {
                            alert(`Managing teacher ${teacher.name}`)
                          }}
                          style={{ 
                            padding: '0.25rem 0.5rem', 
                            background: '#2196f3', 
                            color: 'white', 
                            border: 'none', 
                            borderRadius: '4px',
                            cursor: 'pointer'
                          }}
                        >
                          Manage
                        </button>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}

        {selectedTab === 'assignments' && (
          <div className="admin-section">
            <h2>Teacher-Student Assignments</h2>
            <div style={{ marginBottom: '1rem' }}>
              <button
                onClick={loadData}
                style={{ 
                  padding: '0.5rem 1rem', 
                  background: '#4caf50', 
                  color: 'white', 
                  border: 'none', 
                  borderRadius: '4px',
                  cursor: 'pointer'
                }}
              >
                Refresh Data
              </button>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1rem' }}>
              {teachers.map(teacher => {
                const teacherStudents = students.filter(s => s.assigned_teacher === teacher.id)
                return (
                  <div key={teacher.id} style={{ 
                    background: 'white', 
                    padding: '1rem', 
                    borderRadius: '8px',
                    border: '1px solid #e1e1e1'
                  }}>
                    <h3>{teacher.name}</h3>
                    <p>{teacherStudents.length} students assigned</p>
                    {teacherStudents.map(student => (
                      <div key={student.chat_id} style={{ 
                        background: '#f8f9fa', 
                        padding: '0.5rem', 
                        margin: '0.5rem 0', 
                        borderRadius: '4px' 
                      }}>
                        <strong>Student {student.chat_id}</strong>
                        <div style={{ fontSize: '0.9rem', color: '#666' }}>
                          {student.message_count} messages
                        </div>
                      </div>
                    ))}
                  </div>
                )
              })}
            </div>
          </div>
        )}

        {/* Integration Guide */}
        <div className="admin-section" style={{ background: '#e8f5e8', border: '1px solid #4caf50' }}>
          <h2>🚀 Learning Platform Integration</h2>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
            <div>
              <h3>Technical Implementation</h3>
              <ul>
                <li><strong>API Integration:</strong> RESTful endpoints for all operations</li>
                <li><strong>Real-time Updates:</strong> WebSocket support for live messaging</li>
                <li><strong>Authentication:</strong> Token-based auth for secure access</li>
                <li><strong>Database:</strong> Scalable SQLite/PostgreSQL storage</li>
              </ul>
            </div>
            <div>
              <h3>Platform Benefits</h3>
              <ul>
                <li><strong>Instant Communication:</strong> Direct teacher-student messaging</li>
                <li><strong>Course Integration:</strong> Link messages to specific courses</li>
                <li><strong>Progress Tracking:</strong> Monitor student engagement</li>
                <li><strong>Multi-modal Support:</strong> Text, images, files, voice</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default AdminPanel