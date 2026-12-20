import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { apiFetch } from '../api'
import { useAuth } from '../auth/AuthContext'
import { PriorityBadge, StatusBadge } from '../components/Badges'
import type { Task } from '../types'

export function DashboardPage() {
  const { user } = useAuth()
  const [tasks, setTasks] = useState<Task[]>([])
  const [error, setError] = useState('')

  useEffect(() => {
    document.title = 'לוח מידע | ניהול משימות'
  }, [])

  useEffect(() => {
    apiFetch<Task[]>('/task/get_all?search=')
      .then(setTasks)
      .catch((caught) => setError(caught instanceof Error ? caught.message : 'לא ניתן לטעון משימות'))
  }, [])

  const counts = {
    open: tasks.filter((task) => task.status === 'open').length,
    in_progress: tasks.filter((task) => task.status === 'in_progress').length,
    awaiting: tasks.filter((task) => task.status === 'awaiting_approval').length,
    completed: tasks.filter((task) => task.status === 'completed').length,
  }

  return (
    <div>
      <div className="page-heading">
        <div>
          <h1>לוח מידע</h1>
          <p>ברוך הבא, {user?.name}</p>
        </div>
      </div>
      {error && <div className="alert alert-error" role="alert">{error}</div>}
      <div className="stats-grid">
        <div className="stat-card"><span>פתוחות</span><strong>{counts.open}</strong></div>
        <div className="stat-card"><span>בעבודה</span><strong>{counts.in_progress}</strong></div>
        <div className="stat-card"><span>ממתינות לאישור</span><strong>{counts.awaiting}</strong></div>
        <div className="stat-card"><span>הושלמו</span><strong>{counts.completed}</strong></div>
      </div>
      <section className="panel">
        <div className="panel-heading"><h2>משימות אחרונות</h2><Link to="/tasks">כל המשימות</Link></div>
        {tasks.length === 0 ? (
          <div className="empty-state">אין משימות להצגה</div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead><tr><th>משימה</th><th>סטטוס</th><th>עדיפות</th><th>תאריך יעד</th></tr></thead>
              <tbody>
                {tasks.slice(0, 8).map((task) => (
                  <tr key={task.id}>
                    <td><Link to="/tasks/detail" state={{ taskId: task.id }}>{task.title}</Link></td>
                    <td><StatusBadge status={task.status} /></td>
                    <td><PriorityBadge priority={task.priority} /></td>
                    <td>{formatDate(task.due_date)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}

export function formatDate(value: string) {
  return new Intl.DateTimeFormat('he-IL', { dateStyle: 'short' }).format(new Date(value))
}
