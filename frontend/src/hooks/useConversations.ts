import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../lib/api'
import type { ConversationDetail, ConversationSummary, Message } from '../types/api'

export function useConversations() {
  return useQuery<ConversationSummary[]>({
    queryKey: ['conversations'],
    queryFn: () => api.get<ConversationSummary[]>('/conversations'),
  })
}

// Fetching a conversation marks the other party's unread messages as read
// as a side effect on the backend, so every fetch here also invalidates the
// conversation list, which carries the unread badges shown there.
export function useConversation(id: number) {
  const queryClient = useQueryClient()
  return useQuery<ConversationDetail>({
    queryKey: ['conversation', id],
    queryFn: async () => {
      const conversation = await api.get<ConversationDetail>(`/conversations/${id}`)
      queryClient.invalidateQueries({ queryKey: ['conversations'] })
      return conversation
    },
  })
}

export function useReplyToConversation(id: number) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (body: string) => api.post<Message>(`/conversations/${id}/messages`, { body }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['conversation', id] })
      queryClient.invalidateQueries({ queryKey: ['conversations'] })
    },
  })
}
