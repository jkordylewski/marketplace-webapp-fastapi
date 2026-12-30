import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useCurrentUser } from './useAuth'
import { api } from '../lib/api'
import type { Listing, Page } from '../types/api'

// The API has no per-listing is_favorited flag (deferred in the backend --
// it'd need an optional-auth dependency on the public browse/detail
// endpoints). Instead we fetch the user's full favorites list and check
// membership client-side. Fine at this app's scale; wouldn't hold up if a
// user had thousands of favorites, at which point a dedicated flag (or a
// "favorited: true" query param) would be worth adding.
export function useFavorites() {
  const { data: user } = useCurrentUser()
  return useQuery<Page<Listing>>({
    queryKey: ['favorites'],
    queryFn: () => api.get<Page<Listing>>('/favorites?size=100'),
    enabled: !!user,
  })
}

export function useIsFavorited(listingId: number): boolean {
  const { data } = useFavorites()
  return data?.items.some((listing) => listing.id === listingId) ?? false
}

export function useAddFavorite() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (listingId: number) => api.post<void>(`/favorites/${listingId}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['favorites'] }),
  })
}

export function useRemoveFavorite() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (listingId: number) => api.delete<void>(`/favorites/${listingId}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['favorites'] }),
  })
}
