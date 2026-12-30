import { Link } from 'react-router-dom'
import ListingCard from '../components/ListingCard'
import { useFavorites, useRemoveFavorite } from '../hooks/useFavorites'

function FavoritesPage() {
  const { data, isLoading, isError } = useFavorites()
  const removeFavorite = useRemoveFavorite()

  return (
    <div>
      <h1 className="mb-4 text-xl font-semibold text-gray-900">Favorites</h1>

      {isLoading && <p className="text-gray-500">Loading...</p>}
      {isError && <p className="text-red-600">Failed to load your favorites.</p>}
      {data && data.items.length === 0 && (
        <p className="text-gray-500">
          No favorites yet.{' '}
          <Link to="/" className="underline">
            Browse listings
          </Link>
          .
        </p>
      )}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {data?.items.map((listing) => (
          <div key={listing.id} className="relative">
            <ListingCard listing={listing} />
            <button
              type="button"
              onClick={(e) => {
                e.preventDefault()
                e.stopPropagation()
                removeFavorite.mutate(listing.id)
              }}
              className="absolute right-2 top-2 rounded bg-white/90 px-2 py-1 text-xs text-gray-700 shadow hover:text-red-600"
            >
              Remove
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}

export default FavoritesPage
