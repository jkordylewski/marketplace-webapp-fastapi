import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../lib/api'
import type { Listing, ListingStatus } from '../types/api'

export interface ListingCreatePayload {
  title: string
  description: string
  price: string
  category_id: number
  location_label: string
}

export function useListing(id: number) {
  return useQuery<Listing>({
    queryKey: ['listing', id],
    queryFn: () => api.get<Listing>(`/listings/${id}`),
  })
}

export function useCreateListing() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: ListingCreatePayload) => api.post<Listing>('/listings', payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['listings'] })
    },
  })
}

export function useUpdateListing(id: number) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: { status?: ListingStatus }) => api.patch<Listing>(`/listings/${id}`, payload),
    onSuccess: (listing) => {
      queryClient.setQueryData(['listing', id], listing)
      queryClient.invalidateQueries({ queryKey: ['listings'] })
    },
  })
}

export function useDeleteListing(id: number) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => api.delete<void>(`/listings/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['listings'] })
    },
  })
}
