import { Link } from 'react-router-dom'
import type { Listing } from '../types/api'

function ListingCard({ listing }: { listing: Listing }) {
  const thumbnail = listing.images[0]

  return (
    <Link
      to={`/listings/${listing.id}`}
      className="block overflow-hidden rounded-lg border border-gray-200 bg-white p-4 transition-shadow hover:shadow-md"
    >
      <div className="mb-3 flex aspect-square items-center justify-center rounded bg-gray-100 text-sm text-gray-400">
        {thumbnail ? (
          <img
            src={thumbnail.url}
            alt={listing.title}
            className="h-full w-full rounded object-cover"
          />
        ) : (
          'No image'
        )}
      </div>
      <p className="font-semibold text-gray-900">${listing.price}</p>
      <p className="truncate text-sm text-gray-800">{listing.title}</p>
      <p className="text-xs text-gray-500">
        {listing.location_label}
        {listing.distance_km !== null && ` · ${listing.distance_km.toFixed(1)} km`}
      </p>
    </Link>
  )
}

export default ListingCard
