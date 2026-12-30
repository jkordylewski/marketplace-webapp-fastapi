import { Navigate, Outlet } from 'react-router-dom'
import { useCurrentUser } from '../hooks/useAuth'

function RequireAuth() {
  const { data: user, isLoading } = useCurrentUser()

  if (isLoading) return <p className="text-gray-500">Loading...</p>
  if (!user) return <Navigate to="/login" replace />

  return <Outlet />
}

export default RequireAuth
