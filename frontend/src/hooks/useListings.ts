import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../lib/api'
import type { Listing, ListingImage, ListingStatus, Page } from '../types/api'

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

const MY_LISTINGS_PAGE_SIZE = 20

export function useMyListings(page: number) {
  return useQuery<Page<Listing>>({
    queryKey: ['listings', 'mine', page],
    queryFn: () =>
      api.get<Page<Listing>>(`/listings/mine?page=${page}&size=${MY_LISTINGS_PAGE_SIZE}`),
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

export function useUploadListingImage(id: number) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (file: File) => api.upload<ListingImage>(`/listings/${id}/images`, file),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['listing', id] })
    },
  })
}

export function useDeleteListingImage(id: number) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (imageId: number) => api.delete<void>(`/listings/${id}/images/${imageId}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['listing', id] })
    },
  })
}
