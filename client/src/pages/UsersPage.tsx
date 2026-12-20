import { useEffect, useState, type FormEvent } from 'react'
import { apiFetch, ApiError } from '../api'
import type { Role, User } from '../types'

export function UsersPage() {
  const [users, setUsers] = useState<User[]>([])
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [formOpen, setFormOpen] = useState(false)
  const [editing, setEditing] = useState<User | null>(null)
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [name, setName] = useState('')
  const [phone, setPhone] = useState('')
  const [role, setRole] = useState<Role>('developer')

  const load = () => {
    apiFetch<User[]>('/user/get_all')
      .then(setUsers)
      .catch((caught) => setError(caught instanceof Error ? caught.message : 'טעינת המשתמשים נכשלה'))
  }

  useEffect(() => {
    document.title = 'משתמשים | ניהול משימות'
    load()
  }, [])

  const openCreate = () => {
    setEditing(null)
    setUsername('')
    setPassword('')
    setName('')
    setPhone('')
    setRole('developer')
    setFormOpen(true)
  }

  const openEdit = (user: User) => {
    setEditing(user)
    setUsername(user.username)
    setPassword('')
    setName(user.name)
    setPhone(user.phone)
    setRole(user.role)
    setFormOpen(true)
  }

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    setError('')
    setNotice('')
    if (!password.trim()) {
      setError('יש להזין סיסמה בעת יצירה או עדכון משתמש')
      return
    }
    try {
      const body = { username, password, role, name, phone }
      if (editing) {
        await apiFetch<User>(`/user/update/${editing.id}`, { method: 'PUT', body: JSON.stringify(body) })
        setNotice('המשתמש עודכן')
      } else {
        await apiFetch<User>('/user/add', { method: 'POST', body: JSON.stringify(body) })
        setNotice('המשתמש נוצר')
      }
      setFormOpen(false)
      load()
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'שמירת המשתמש נכשלה')
    }
  }

  const remove = async (user: User) => {
    if (!window.confirm(`למחוק את המשתמש "${user.name}"?`)) return
    setError('')
    setNotice('')
    try {
      await apiFetch<void>(`/user/delete/${user.id}`, { method: 'DELETE' })
      setNotice('המשתמש נמחק')
      load()
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'מחיקת המשתמש נכשלה')
    }
  }

  return (
    <div>
      <div className="page-heading">
        <div><h1>משתמשים</h1><p>ניהול חשבונות ותפקידים</p></div>
        <button className="button button-primary" type="button" onClick={openCreate}>משתמש חדש</button>
      </div>
      {error && <div className="alert alert-error" role="alert">{error}</div>}
      {notice && <div className="alert alert-success" role="status">{notice}</div>}
      <section className="panel">
        {users.length === 0 ? <div className="empty-state">אין משתמשים להצגה</div> : (
          <div className="table-wrap">
            <table>
              <thead><tr><th>שם</th><th>שם משתמש</th><th>תפקיד</th><th>טלפון</th><th>פעולות</th></tr></thead>
              <tbody>
                {users.map((user) => (
                  <tr key={user.id}>
                    <td>{user.name}</td><td>{user.username}</td><td>{roleLabel(user.role)}</td><td>{user.phone || '—'}</td>
                    <td>
                      <div className="button-row compact">
                        <button className="button button-secondary" type="button" onClick={() => openEdit(user)}>עריכה</button>
                        <button className="button button-danger" type="button" onClick={() => void remove(user)}>מחיקה</button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {formOpen && (
        <div className="modal-backdrop" role="presentation">
          <form className="modal" onSubmit={submit}>
            <div className="modal-heading">
              <h2>{editing ? 'עריכת משתמש' : 'משתמש חדש'}</h2>
              <button className="icon-button" type="button" onClick={() => setFormOpen(false)}>×</button>
            </div>
            <label>שם משתמש<input value={username} onChange={(event) => setUsername(event.target.value)} autoComplete="off" required /></label>
            <label>{editing ? 'סיסמה חדשה' : 'סיסמה'}<input type="password" value={password} onChange={(event) => setPassword(event.target.value)} autoComplete="new-password" required /></label>
            <label>שם מלא<input value={name} onChange={(event) => setName(event.target.value)} required /></label>
            <label>טלפון<input value={phone} onChange={(event) => setPhone(event.target.value)} /></label>
            <label>תפקיד
              <select value={role} onChange={(event) => setRole(event.target.value as Role)}>
                <option value="admin">מנהל</option><option value="developer">מפתח</option><option value="viewer">צופה</option>
              </select>
            </label>
            <div className="modal-actions">
              <button className="button button-secondary" type="button" onClick={() => setFormOpen(false)}>ביטול</button>
              <button className="button button-primary" type="submit">שמירה</button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}

function roleLabel(role: Role) {
  if (role === 'admin') return 'מנהל'
  if (role === 'developer') return 'מפתח'
  return 'צופה'
}
