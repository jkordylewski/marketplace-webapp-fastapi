import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { ApiError, api } from '../lib/api'
import type { User } from '../types/api'

// "Who am I" lives in the query cache under this key rather than a
// separate auth context -- there's no token to hold locally with
// cookie-based auth, so the question is always "what does the backend
// say right now," which is exactly what useQuery already models.
const ME_KEY = ['me']

export function useCurrentUser() {
  return useQuery<User | null>({
    queryKey: ME_KEY,
    queryFn: async () => {
      try {
        return await api.get<User>('/auth/me')
      } catch (err) {
        if (err instanceof ApiError && err.status === 401) {
          return null
        }
        throw err
      }
    },
    staleTime: 60_000,
  })
}

export function useLogin() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: { email: string; password: string }) =>
      api.post<User>('/auth/login', payload),
    onSuccess: (user) => {
      queryClient.setQueryData(ME_KEY, user)
    },
  })
}

export function useRegister() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: { email: string; password: string; display_name: string }) =>
      api.post<User>('/auth/register', payload),
    onSuccess: (user) => {
      queryClient.setQueryData(ME_KEY, user)
    },
  })
}

export function useLogout() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => api.post<void>('/auth/logout'),
    onSuccess: () => {
      queryClient.setQueryData(ME_KEY, null)
    },
  })
}
