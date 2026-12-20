import { useEffect, useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { apiFetch, ApiError } from '../api'
import { useAuth } from '../auth/AuthContext'
import { PriorityBadge, StatusBadge } from '../components/Badges'
import type { Priority, Project, Task, TaskStatus, User } from '../types'

const statuses: TaskStatus[] = ['open', 'in_progress', 'awaiting_approval', 'returned', 'completed']
const priorities: Priority[] = ['critical', 'high', 'medium', 'low']

export function TasksPage() {
  const { user } = useAuth()
  const [tasks, setTasks] = useState<Task[]>([])
  const [projects, setProjects] = useState<Project[]>([])
  const [developers, setDevelopers] = useState<User[]>([])
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [priority, setPriority] = useState('')
  const [projectId, setProjectId] = useState('')
  const [dueDate, setDueDate] = useState('')
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [formOpen, setFormOpen] = useState(false)

  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [newPriority, setNewPriority] = useState<Priority>('medium')
  const [newProjectId, setNewProjectId] = useState('')
  const [newDeveloperId, setNewDeveloperId] = useState('')
  const [newDueDate, setNewDueDate] = useState('')

  const loadTasks = () => {
    const params = new URLSearchParams()
    params.set('search', search)
    if (status) params.set('status', status)
    if (priority) params.set('priority', priority)
    if (projectId) params.set('project_id', projectId)
    if (dueDate) params.set('due_date', dueDate)
    apiFetch<Task[]>(`/task/get_all?${params.toString()}`)
      .then(setTasks)
      .catch((caught) => setError(caught instanceof Error ? caught.message : 'טעינת המשימות נכשלה'))
  }

  useEffect(() => {
    document.title = 'משימות | ניהול משימות'
    loadTasks()
  }, [])

  useEffect(() => {
    if (user?.role !== 'admin') return
    Promise.all([
      apiFetch<Project[]>('/projects/get_all'),
      apiFetch<User[]>('/user/get_all'),
    ]).then(([projectList, users]) => {
      setProjects(projectList)
      setDevelopers(users.filter((item) => item.role === 'developer'))
    }).catch((caught) => setError(caught instanceof Error ? caught.message : 'טעינת נתוני הטופס נכשלה'))
  }, [user])

  const submitFilters = (event: FormEvent) => {
    event.preventDefault()
    setError('')
    loadTasks()
  }

  const openCreate = () => {
    setTitle('')
    setDescription('')
    setNewPriority('medium')
    setNewProjectId(projects[0]?.id ?? '')
    setNewDeveloperId('')
    setNewDueDate('')
    setFormOpen(true)
  }

  const createTask = async (event: FormEvent) => {
    event.preventDefault()
    setError('')
    setNotice('')
    try {
      await apiFetch<Task>('/task/add', {
        method: 'POST',
        body: JSON.stringify({
          project_id: newProjectId,
          title,
          description,
          priority: newPriority,
          due_date: new Date(newDueDate).toISOString(),
          developer_id: newDeveloperId || null,
        }),
      })
      setNotice('המשימה נוצרה')
      setFormOpen(false)
      loadTasks()
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'יצירת המשימה נכשלה')
    }
  }

  return (
    <div>
      <div className="page-heading">
        <div><h1>משימות</h1><p>חיפוש, סינון ועבודה על משימות</p></div>
        {user?.role === 'admin' && <button className="button button-primary" type="button" onClick={openCreate}>משימה חדשה</button>}
      </div>
      {error && <div className="alert alert-error" role="alert">{error}</div>}
      {notice && <div className="alert alert-success" role="status">{notice}</div>}
      <form className="filters panel" onSubmit={submitFilters}>
        <label>חיפוש<input value={search} onChange={(event) => setSearch(event.target.value)} /></label>
        <label>סטטוס
          <select value={status} onChange={(event) => setStatus(event.target.value)}>
            <option value="">הכל</option>
            {statuses.map((item) => <option value={item} key={item}>{statusLabel(item)}</option>)}
          </select>
        </label>
        <label>עדיפות
          <select value={priority} onChange={(event) => setPriority(event.target.value)}>
            <option value="">הכל</option>
            {priorities.map((item) => <option value={item} key={item}>{priorityLabel(item)}</option>)}
          </select>
        </label>
        {user?.role === 'admin' && (
          <label>פרויקט
            <select value={projectId} onChange={(event) => setProjectId(event.target.value)}>
              <option value="">הכל</option>
              {projects.map((project) => <option value={project.id} key={project.id}>{project.project_name}</option>)}
            </select>
          </label>
        )}
        <label>תאריך יעד<input type="date" value={dueDate} onChange={(event) => setDueDate(event.target.value)} /></label>
        <button className="button button-primary" type="submit">סינון</button>
      </form>
      <section className="panel">
        {tasks.length === 0 ? <div className="empty-state">אין משימות שמתאימות לסינון</div> : (
          <div className="table-wrap">
            <table>
              <thead><tr><th>משימה</th><th>סטטוס</th><th>עדיפות</th><th>תאריך יעד</th></tr></thead>
              <tbody>{tasks.map((task) => (
                <tr key={task.id}>
                  <td><Link to="/tasks/detail" state={{ taskId: task.id }}>{task.title}</Link></td>
                  <td><StatusBadge status={task.status} /></td>
                  <td><PriorityBadge priority={task.priority} /></td>
                  <td>{new Intl.DateTimeFormat('he-IL', { dateStyle: 'short' }).format(new Date(task.due_date))}</td>
                </tr>
              ))}</tbody>
            </table>
          </div>
        )}
      </section>

      {formOpen && (
        <div className="modal-backdrop" role="presentation">
          <form className="modal" onSubmit={createTask}>
            <div className="modal-heading"><h2>משימה חדשה</h2><button className="icon-button" type="button" onClick={() => setFormOpen(false)}>×</button></div>
            <label>פרויקט
              <select value={newProjectId} onChange={(event) => setNewProjectId(event.target.value)} required>
                <option value="">בחרו פרויקט</option>
                {projects.map((project) => <option value={project.id} key={project.id}>{project.project_name}</option>)}
              </select>
            </label>
            <label>כותרת<input value={title} onChange={(event) => setTitle(event.target.value)} required /></label>
            <label>תיאור<textarea value={description} onChange={(event) => setDescription(event.target.value)} required /></label>
            <label>עדיפות
              <select value={newPriority} onChange={(event) => setNewPriority(event.target.value as Priority)}>
                {priorities.map((item) => <option value={item} key={item}>{priorityLabel(item)}</option>)}
              </select>
            </label>
            <label>מפתח (אופציונלי)
              <select value={newDeveloperId} onChange={(event) => setNewDeveloperId(event.target.value)}>
                <option value="">לא משויכת</option>
                {developers.map((developer) => <option value={developer.id} key={developer.id}>{developer.name}</option>)}
              </select>
            </label>
            <label>תאריך יעד<input type="datetime-local" value={newDueDate} onChange={(event) => setNewDueDate(event.target.value)} required /></label>
            <div className="modal-actions">
              <button className="button button-secondary" type="button" onClick={() => setFormOpen(false)}>ביטול</button>
              <button className="button button-primary" type="submit">יצירה</button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}

function statusLabel(status: TaskStatus) {
  const map: Record<TaskStatus, string> = {
    open: 'פתוחה', in_progress: 'בעבודה', awaiting_approval: 'ממתינה לאישור',
    returned: 'הוחזרה לתיקון', completed: 'הושלמה',
  }
  return map[status]
}

function priorityLabel(priority: Priority) {
  const map: Record<Priority, string> = { critical: 'קריטית', high: 'גבוהה', medium: 'בינונית', low: 'נמוכה' }
  return map[priority]
}
