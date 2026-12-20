import type { Priority, TaskStatus } from '../types'

export function StatusBadge({ status }: { status: TaskStatus }) {
  const labels: Record<TaskStatus, string> = {
    open: 'פתוחה',
    in_progress: 'בעבודה',
    awaiting_approval: 'ממתינה לאישור',
    returned: 'הוחזרה לתיקון',
    completed: 'הושלמה',
  }
  return <span className={`badge status-${status}`}>{labels[status]}</span>
}

export function PriorityBadge({ priority }: { priority: Priority }) {
  const labels: Record<Priority, string> = {
    critical: 'קריטית',
    high: 'גבוהה',
    medium: 'בינונית',
    low: 'נמוכה',
  }
  return <span className={`badge priority-${priority}`}>{labels[priority]}</span>
}
