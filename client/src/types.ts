export type Role = 'admin' | 'developer' | 'viewer'
export type Priority = 'critical' | 'high' | 'medium' | 'low'
export type TaskStatus =
  | 'open'
  | 'in_progress'
  | 'awaiting_approval'
  | 'returned'
  | 'completed'

export interface User {
  id: string
  username: string
  role: Role
  name: string
  phone: string
}

export interface Project {
  id: string
  project_name: string
  description: string
  created_at: string
  admin_id: string
  admin_name: string | null
}

export interface Task {
  id: string
  project_id: string
  title: string
  description: string
  priority: Priority
  status: TaskStatus
  created_at: string
  due_date: string
  completed_at: string | null
  developer_id: string | null
  developer_name: string | null
}

export interface Comment {
  id: string
  content: string
  task_id: string
  user_id: string
  created_at: string
}

export interface HistoryItem {
  id: string
  task_id: string
  user_id: string
  field: string
  old_value: string
  new_value: string
  created_at: string
  user_name: string | null
  old_display_value: string | null
  new_display_value: string | null
}
