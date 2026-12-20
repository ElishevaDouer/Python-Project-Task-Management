import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from '../App'

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

describe('ממשק ההתחברות', () => {
  it('מציג מסך התחברות כאשר אין משתמש מחובר', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ detail: 'Not authenticated' }), {
        status: 401,
        headers: { 'Content-Type': 'application/json' },
      }),
    ))

    render(<App />)
    expect(await screen.findByRole('heading', { name: 'התחברות למערכת' })).toBeInTheDocument()
  })

  it('שולח התחברות ומציג את שם המשתמש לאחר הצלחה', async () => {
    const fetchMock = vi.fn()
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ detail: 'Not authenticated' }), {
          status: 401,
          headers: { 'Content-Type': 'application/json' },
        }),
      )
      .mockResolvedValueOnce(
        new Response(JSON.stringify({
          id: '1',
          username: 'admin',
          role: 'admin',
          name: 'מנהל מערכת',
          phone: '',
        }), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        }),
      )
    vi.stubGlobal('fetch', fetchMock)

    render(<App />)
    const user = userEvent.setup()
    await user.type(await screen.findByLabelText('שם משתמש'), 'admin')
    await user.type(screen.getByLabelText('סיסמה'), 'secret')
    await user.click(screen.getByRole('button', { name: 'התחברות' }))

    expect(await screen.findByText('מנהל מערכת')).toBeInTheDocument()
  })

  it('לא מציג מזהה משימה בכתובת הקישור או בטקסט', async () => {
    const taskId = 'c0d0a31e-5a0f-4d7e-a531-c8b606fb7b30'
    vi.stubGlobal('fetch', vi.fn((input: RequestInfo | URL) => {
      const url = String(input)
      if (url.endsWith('/auth/me')) {
        return Promise.resolve(new Response(JSON.stringify({
          id: 'user-id',
          username: 'admin',
          role: 'admin',
          name: 'מנהל מערכת',
          phone: '',
        }), { status: 200, headers: { 'Content-Type': 'application/json' } }))
      }
      if (url.includes('/task/get_all')) {
        return Promise.resolve(new Response(JSON.stringify([{
          id: taskId,
          project_id: 'project-id',
          title: 'משימת בדיקה',
          description: 'תיאור',
          priority: 'medium',
          status: 'open',
          created_at: '2026-01-01T10:00:00',
          due_date: '2026-02-01T10:00:00',
          completed_at: null,
          developer_id: null,
          developer_name: null,
        }]), { status: 200, headers: { 'Content-Type': 'application/json' } }))
      }
      return Promise.reject(new Error(`Unexpected request: ${url}`))
    }))

    render(<App />)
    const taskLink = await screen.findByRole('link', { name: 'משימת בדיקה' })
    expect(taskLink).toHaveAttribute('href', '/tasks/detail')
    expect(screen.queryByText(taskId)).not.toBeInTheDocument()
  })
})
