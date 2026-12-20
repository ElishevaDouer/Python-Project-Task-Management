import { useEffect, useState, type FormEvent } from 'react'
import { apiFetch, ApiError } from '../api'
import { useAuth } from '../auth/AuthContext'
import type { Project } from '../types'

export function ProjectsPage() {
  const { user } = useAuth()
  const [projects, setProjects] = useState<Project[]>([])
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [formOpen, setFormOpen] = useState(false)
  const [editing, setEditing] = useState<Project | null>(null)
  const [projectName, setProjectName] = useState('')
  const [description, setDescription] = useState('')

  const load = () => {
    apiFetch<Project[]>('/projects/get_all')
      .then(setProjects)
      .catch((caught) => setError(caught instanceof Error ? caught.message : 'הטעינה נכשלה'))
  }

  useEffect(() => {
    document.title = 'פרויקטים | ניהול משימות'
    load()
  }, [])

  const openCreate = () => {
    setEditing(null)
    setProjectName('')
    setDescription('')
    setFormOpen(true)
  }

  const openEdit = (project: Project) => {
    setEditing(project)
    setProjectName(project.project_name)
    setDescription(project.description)
    setFormOpen(true)
  }

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    setError('')
    setNotice('')
    try {
      if (editing) {
        await apiFetch<Project>(`/projects/update/${editing.id}`, {
          method: 'PUT',
          body: JSON.stringify({ project_name: projectName, description }),
        })
        setNotice('הפרויקט עודכן')
      } else {
        await apiFetch<Project>('/projects/add', {
          method: 'POST',
          body: JSON.stringify({ project_name: projectName, description }),
        })
        setNotice('הפרויקט נוצר')
      }
      setFormOpen(false)
      load()
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'שמירת הפרויקט נכשלה')
    }
  }

  const remove = async (project: Project) => {
    if (!window.confirm(`למחוק את הפרויקט "${project.project_name}"?`)) return
    setError('')
    setNotice('')
    try {
      await apiFetch<void>(`/projects/delete/${project.id}`, { method: 'DELETE' })
      setNotice('הפרויקט נמחק')
      load()
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'מחיקת הפרויקט נכשלה')
    }
  }

  return (
    <div>
      <div className="page-heading">
        <div><h1>פרויקטים</h1><p>רשימת הפרויקטים במערכת</p></div>
        {user?.role === 'admin' && (
          <button className="button button-primary" type="button" onClick={openCreate}>פרויקט חדש</button>
        )}
      </div>
      {error && <div className="alert alert-error" role="alert">{error}</div>}
      {notice && <div className="alert alert-success" role="status">{notice}</div>}
      <section className="panel">
        {projects.length === 0 ? <div className="empty-state">אין פרויקטים להצגה</div> : (
          <div className="cards-grid">
            {projects.map((project) => (
              <article className="project-card" key={project.id}>
                <h2>{project.project_name}</h2>
                <p>{project.description}</p>
                <small>מנהל הפרויקט: {project.admin_name ?? 'שם המנהל אינו זמין'}</small>
                <small>נוצר: {new Intl.DateTimeFormat('he-IL', { dateStyle: 'short' }).format(new Date(project.created_at))}</small>
                {user?.role === 'admin' && (
                  <div className="card-actions">
                    <button className="button button-secondary" type="button" onClick={() => openEdit(project)}>עריכה</button>
                    <button className="button button-danger" type="button" onClick={() => void remove(project)}>מחיקה</button>
                  </div>
                )}
              </article>
            ))}
          </div>
        )}
      </section>

      {formOpen && (
        <div className="modal-backdrop" role="presentation">
          <form className="modal" onSubmit={submit}>
            <div className="modal-heading">
              <h2>{editing ? 'עריכת פרויקט' : 'פרויקט חדש'}</h2>
              <button className="icon-button" type="button" aria-label="סגור" onClick={() => setFormOpen(false)}>×</button>
            </div>
            <label>שם הפרויקט<input value={projectName} onChange={(event) => setProjectName(event.target.value)} required /></label>
            <label>תיאור<textarea value={description} onChange={(event) => setDescription(event.target.value)} required /></label>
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
