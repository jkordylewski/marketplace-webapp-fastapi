import { useState } from 'react'
import { Link } from 'react-router-dom'
import ListingCard from '../components/ListingCard'
import Pagination from '../components/Pagination'
import { useMyListings } from '../hooks/useListings'

function MyListingsPage() {
  const [page, setPage] = useState(1)
  const { data, isLoading, isError } = useMyListings(page)

  const totalPages = data ? Math.max(1, Math.ceil(data.total / data.size)) : 1

  return (
    <div>
      <h1 className="mb-4 text-xl font-semibold text-gray-900">My Listings</h1>

      {isLoading && <p className="text-gray-500">Loading...</p>}
      {isError && <p className="text-red-600">Failed to load your listings.</p>}
      {data && data.items.length === 0 && (
        <p className="text-gray-500">
          You haven't posted anything yet.{' '}
          <Link to="/listings/new" className="underline">
            Post an item
          </Link>
          .
        </p>
      )}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {data?.items.map((listing) => (
          <ListingCard key={listing.id} listing={listing} />
        ))}
      </div>

      <Pagination page={page} totalPages={totalPages} onPageChange={setPage} />
    </div>
  )
}

export default MyListingsPage
