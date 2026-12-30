import { useQuery } from '@tanstack/react-query'
import { api } from '../lib/api'
import type { Category } from '../types/api'

export function useCategories() {
  return useQuery<Category[]>({
    queryKey: ['categories'],
    queryFn: () => api.get<Category[]>('/categories'),
  })
}
