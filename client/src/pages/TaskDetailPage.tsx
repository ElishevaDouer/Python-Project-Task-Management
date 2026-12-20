import { useEffect, useState, type FormEvent } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { apiFetch, ApiError } from '../api'
import { useAuth } from '../auth/AuthContext'
import { PriorityBadge, StatusBadge } from '../components/Badges'
import type { Comment, HistoryItem, Priority, Project, Task } from '../types'

export function TaskDetailPage() {
  const location = useLocation()
  const taskId = (location.state as { taskId?: string } | null)?.taskId
  const navigate = useNavigate()
  const { user } = useAuth()
  const [task, setTask] = useState<Task | null>(null)
  const [project, setProject] = useState<Project | null>(null)
  const [comments, setComments] = useState<Comment[]>([])
  const [history, setHistory] = useState<HistoryItem[]>([])
  const [commentText, setCommentText] = useState('')
  const [returnText, setReturnText] = useState('')
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [editOpen, setEditOpen] = useState(false)
  const [returnOpen, setReturnOpen] = useState(false)
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [priority, setPriority] = useState<Priority>('medium')
  const [dueDate, setDueDate] = useState('')

  const load = async () => {
    if (!taskId) return
    setError('')
    try {
      const loaded = await apiFetch<Task>(`/task/get/${taskId}`)
      setTask(loaded)
      setTitle(loaded.title)
      setDescription(loaded.description)
      setPriority(loaded.priority)
      setDueDate(loaded.due_date.slice(0, 16))
      const [loadedProject, loadedComments, loadedHistory] = await Promise.all([
        apiFetch<Project>(`/projects/get/${loaded.project_id}`).catch(() => null),
        apiFetch<Comment[]>(`/task/${taskId}/comments`).catch((caught: unknown) =>
          caught instanceof ApiError && caught.status === 403 ? [] : Promise.reject(caught)),
        apiFetch<HistoryItem[]>(`/task/${taskId}/history`).catch((caught: unknown) =>
          caught instanceof ApiError && caught.status === 403 ? [] : Promise.reject(caught)),
      ])
      setProject(loadedProject)
      setComments(loadedComments)
      setHistory(loadedHistory)
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'טעינת המשימה נכשלה')
    }
  }

  useEffect(() => {
    void load()
  }, [taskId])

  useEffect(() => {
    if (task) document.title = `${task.title} | ניהול משימות`
  }, [task])

  const act = async (path: string, method = 'POST', body?: unknown) => {
    if (!taskId) return
    setError('')
    setNotice('')
    try {
      const updated = await apiFetch<Task>(`/task/${taskId}/${path}`, {
        method,
        body: body === undefined ? undefined : JSON.stringify(body),
      })
      setTask(updated)
      setNotice('הפעולה בוצעה בהצלחה')
      await load()
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'הפעולה נכשלה')
    }
  }

  const addComment = async (event: FormEvent) => {
    event.preventDefault()
    if (!taskId) return
    setError('')
    try {
      await apiFetch<Comment>(`/task/${taskId}/comments`, {
        method: 'POST',
        body: JSON.stringify({ content: commentText }),
      })
      setCommentText('')
      setNotice('ההערה נוספה')
      await load()
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'הוספת ההערה נכשלה')
    }
  }

  const saveEdit = async (event: FormEvent) => {
    event.preventDefault()
    if (!taskId) return
    setError('')
    try {
      await apiFetch<Task>(`/task/${taskId}`, {
        method: 'PATCH',
        body: JSON.stringify({
          title,
          description,
          priority,
          due_date: new Date(dueDate).toISOString(),
        }),
      })
      setEditOpen(false)
      setNotice('פרטי המשימה עודכנו')
      await load()
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'עדכון המשימה נכשל')
    }
  }

  const deleteTask = async () => {
    if (!taskId || !task || !window.confirm(`למחוק את המשימה "${task.title}"?`)) return
    setError('')
    try {
      await apiFetch<void>(`/task/${taskId}`, { method: 'DELETE' })
      navigate('/tasks')
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'מחיקת המשימה נכשלה')
    }
  }

  const submitReturn = async (event: FormEvent) => {
    event.preventDefault()
    if (!returnText.trim()) {
      setError('יש להזין הערה המסבירה מה לתקן')
      return
    }
    await act('return', 'POST', { content: returnText })
    setReturnOpen(false)
  }

  if (!task) {
    return error
      ? <div className="alert alert-error" role="alert">{error}</div>
      : <div className="loading">טוען משימה...</div>
  }

  const canViewConversation = user?.role === 'admin' ||
    (user?.role === 'developer' &&
      (task.developer_id === user.id || (task.developer_id === null && task.status === 'open')))
  const canAddComment = user?.role === 'admin' ||
    (user?.role === 'developer' && task.developer_id === user.id)

  if (!taskId) {
    return (
      <div className="alert alert-error" role="alert">
        לא נבחרה משימה. חזרו לרשימת המשימות ובחרו משימה.
        <div><Link to="/tasks">חזרה למשימות</Link></div>
      </div>
    )
  }

  return (
    <div>
      <Link className="back-link" to="/tasks">← חזרה למשימות</Link>
      <div className="page-heading task-heading">
        <div>
          <h1>{task.title}</h1>
          <div className="inline-badges"><StatusBadge status={task.status} /><PriorityBadge priority={task.priority} /></div>
        </div>
        {user?.role === 'admin' && (
          <div className="button-row">
            <button className="button button-secondary" type="button" onClick={() => setEditOpen(true)}>עריכה</button>
            <button className="button button-danger" type="button" onClick={() => void deleteTask()}>מחיקה</button>
          </div>
        )}
      </div>
      {error && <div className="alert alert-error" role="alert">{error}</div>}
      {notice && <div className="alert alert-success" role="status">{notice}</div>}

      <div className="detail-grid">
        <section className="panel detail-main">
          <h2>פרטי המשימה</h2>
          <p className="task-description">{task.description}</p>
          <dl className="details-list">
            <div><dt>פרויקט</dt><dd>{project?.project_name ?? 'שם הפרויקט אינו זמין'}</dd></div>
            <div><dt>מנהל הפרויקט</dt><dd>{project?.admin_name ?? 'שם המנהל אינו זמין'}</dd></div>
            <div><dt>תאריך יעד</dt><dd>{new Intl.DateTimeFormat('he-IL', { dateStyle: 'short' }).format(new Date(task.due_date))}</dd></div>
            <div><dt>מפתח אחראי</dt><dd>{task.developer_name ?? (task.developer_id ? 'שם המפתח אינו זמין' : 'לא משויכת')}</dd></div>
            <div><dt>תאריך סיום</dt><dd>{task.completed_at ? new Intl.DateTimeFormat('he-IL', { dateStyle: 'short' }).format(new Date(task.completed_at)) : 'טרם הסתיימה'}</dd></div>
          </dl>
          <div className="button-row">
            {user?.role === 'developer' && task.status === 'open' && task.developer_id === null &&
              <button className="button button-primary" type="button" onClick={() => void act('claim')}>תביעה</button>}
            {user?.role === 'developer' && task.status === 'in_progress' && task.developer_id === user.id &&
              <button className="button button-primary" type="button" onClick={() => void act('submit')}>הגשה לבדיקה</button>}
            {user?.role === 'developer' && task.status === 'returned' && task.developer_id === user.id &&
              <button className="button button-primary" type="button" onClick={() => void act('resume')}>המשך עבודה</button>}
            {user?.role === 'admin' && task.status === 'awaiting_approval' &&
              <>
                <button className="button button-primary" type="button" onClick={() => void act('approve')}>אישור</button>
                <button className="button button-danger" type="button" onClick={() => setReturnOpen(true)}>החזרה לתיקון</button>
              </>}
          </div>
        </section>

        {canViewConversation && (
          <section className="panel conversation">
            <h2>הערות</h2>
            {comments.length === 0 ? <div className="empty-state">אין הערות</div> : (
              <ul className="comment-list">
                {comments.map((comment) => (
                  <li key={comment.id}>
                    <p>{comment.content}</p>
                    <small>{new Intl.DateTimeFormat('he-IL', { dateStyle: 'short', timeStyle: 'short' }).format(new Date(comment.created_at))}</small>
                  </li>
                ))}
              </ul>
            )}
            {canAddComment && (
              <form className="comment-form" onSubmit={addComment}>
                <label>הערה חדשה<textarea value={commentText} onChange={(event) => setCommentText(event.target.value)} required /></label>
                <button className="button button-primary" type="submit">הוספה</button>
              </form>
            )}
          </section>
        )}
      </div>

      {canViewConversation && (
        <section className="panel history-panel">
          <h2>היסטוריית שינויים</h2>
          {history.length === 0 ? <div className="empty-state">אין שינויים מתועדים</div> : (
            <ul className="history-list">
              {history.map((item) => (
                <li key={item.id}>
                  <strong>{historyFieldLabel(item.field)}</strong>: {item.old_display_value ?? '—'} ← {item.new_display_value ?? '—'}
                  <span> · {item.user_name ?? 'משתמש לא זמין'}</span>
                  <small>{new Intl.DateTimeFormat('he-IL', { dateStyle: 'short', timeStyle: 'short' }).format(new Date(item.created_at))}</small>
                </li>
              ))}
            </ul>
          )}
        </section>
      )}

      {editOpen && (
        <div className="modal-backdrop" role="presentation">
          <form className="modal" onSubmit={saveEdit}>
            <div className="modal-heading"><h2>עריכת משימה</h2><button className="icon-button" type="button" onClick={() => setEditOpen(false)}>×</button></div>
            <label>כותרת<input value={title} onChange={(event) => setTitle(event.target.value)} required /></label>
            <label>תיאור<textarea value={description} onChange={(event) => setDescription(event.target.value)} required /></label>
            <label>עדיפות
              <select value={priority} onChange={(event) => setPriority(event.target.value as Priority)}>
                <option value="critical">קריטית</option><option value="high">גבוהה</option><option value="medium">בינונית</option><option value="low">נמוכה</option>
              </select>
            </label>
            <label>תאריך יעד<input type="datetime-local" value={dueDate} onChange={(event) => setDueDate(event.target.value)} required /></label>
            <div className="modal-actions">
              <button className="button button-secondary" type="button" onClick={() => setEditOpen(false)}>ביטול</button>
              <button className="button button-primary" type="submit">שמירה</button>
            </div>
          </form>
        </div>
      )}

      {returnOpen && (
        <div className="modal-backdrop" role="presentation">
          <form className="modal" onSubmit={submitReturn}>
            <div className="modal-heading"><h2>החזרה לתיקון</h2><button className="icon-button" type="button" onClick={() => setReturnOpen(false)}>×</button></div>
            <label>הערה לתיקון<textarea value={returnText} onChange={(event) => setReturnText(event.target.value)} required /></label>
            <div className="modal-actions">
              <button className="button button-secondary" type="button" onClick={() => setReturnOpen(false)}>ביטול</button>
              <button className="button button-danger" type="submit">החזרה</button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}

function historyFieldLabel(field: string) {
  const labels: Record<string, string> = {
    title: 'כותרת',
    description: 'תיאור',
    priority: 'עדיפות',
    status: 'סטטוס',
    due_date: 'תאריך יעד',
    developer: 'מפתח אחראי',
  }
  return labels[field] ?? 'שינוי'
}
