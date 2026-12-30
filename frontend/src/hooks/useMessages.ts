import { useMutation } from '@tanstack/react-query'
import { api } from '../lib/api'
import type { Message } from '../types/api'

export function useMessageSeller(listingId: number) {
  return useMutation({
    mutationFn: (body: string) => api.post<Message>(`/listings/${listingId}/messages`, { body }),
  })
}
