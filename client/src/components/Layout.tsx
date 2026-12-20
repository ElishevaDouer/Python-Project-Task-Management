import { NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'

export function Layout() {
  const { user, logout } = useAuth()
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">ניהול משימות</div>
        <nav aria-label="ניווט ראשי">
          <NavLink to="/">לוח מידע</NavLink>
          <NavLink to="/projects">פרויקטים</NavLink>
          <NavLink to="/tasks">משימות</NavLink>
          {user?.role === 'admin' && <NavLink to="/users">משתמשים</NavLink>}
        </nav>
      </aside>
      <div className="main-area">
        <header className="topbar">
          <div>
            <strong>{user?.name}</strong>
            <span className="role-label">{roleLabel(user?.role)}</span>
          </div>
          <button className="button button-secondary" type="button" onClick={() => void logout()}>
            התנתקות
          </button>
        </header>
        <main className="content"><Outlet /></main>
      </div>
    </div>
  )
}

function roleLabel(role: string | undefined) {
  if (role === 'admin') return 'מנהל'
  if (role === 'developer') return 'מפתח'
  if (role === 'viewer') return 'צופה'
  return ''
}
