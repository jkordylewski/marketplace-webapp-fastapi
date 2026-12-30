import { useRef, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { useCurrentUser } from '../hooks/useAuth'
import { useAddFavorite, useIsFavorited, useRemoveFavorite } from '../hooks/useFavorites'
import {
  useDeleteListing,
  useDeleteListingImage,
  useListing,
  useUpdateListing,
  useUploadListingImage,
} from '../hooks/useListings'
import { useMessageSeller } from '../hooks/useMessages'
import { ApiError } from '../lib/api'

// Must match MAX_IMAGES_PER_LISTING in app/api/routes/listings.py -- there's
// no shared schema between frontend and backend to derive this from.
const MAX_IMAGES_PER_LISTING = 8

function ListingDetailPage() {
  const { id } = useParams()
  const listingId = Number(id)
  const navigate = useNavigate()

  const { data: listing, isLoading, isError } = useListing(listingId)
  const { data: currentUser } = useCurrentUser()

  const isFavorited = useIsFavorited(listingId)
  const addFavorite = useAddFavorite()
  const removeFavorite = useRemoveFavorite()

  const updateListing = useUpdateListing(listingId)
  const deleteListing = useDeleteListing(listingId)

  const messageSeller = useMessageSeller(listingId)
  const [messageBody, setMessageBody] = useState('')

  const uploadImage = useUploadListingImage(listingId)
  const deleteImage = useDeleteListingImage(listingId)
  const [uploadError, setUploadError] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  if (isLoading) return <p className="text-gray-500">Loading...</p>
  if (isError || !listing) return <p className="text-red-600">Listing not found.</p>

  const isOwner = currentUser?.id === listing.seller.id
  const canMessage = Boolean(currentUser) && !isOwner

  function handleToggleFavorite() {
    if (isFavorited) {
      removeFavorite.mutate(listingId)
    } else {
      addFavorite.mutate(listingId)
    }
  }

  function handleSendMessage(e: React.FormEvent) {
    e.preventDefault()
    messageSeller.mutate(messageBody, {
      onSuccess: () => setMessageBody(''),
    })
  }

  function handleMarkSold() {
    updateListing.mutate({ status: 'sold' })
  }

  function handleDelete() {
    if (!window.confirm('Delete this listing? This cannot be undone.')) return
    deleteListing.mutate(undefined, {
      onSuccess: () => navigate('/'),
    })
  }

  function handleFileSelected(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    if (!file) return
    setUploadError(null)
    uploadImage.mutate(file, {
      onError: (err) => setUploadError(err instanceof ApiError ? String(err.detail) : 'Upload failed'),
    })
    e.target.value = ''
  }

  function handleDeleteImage(imageId: number) {
    deleteImage.mutate(imageId)
  }

  return (
    <div className="grid grid-cols-1 gap-8 lg:grid-cols-3">
      <div className="lg:col-span-2">
        <div className="mb-2 flex aspect-video items-center justify-center rounded bg-gray-100 text-gray-400">
          {listing.images[0] ? (
            <img
              src={listing.images[0].url}
              alt={listing.title}
              className="h-full w-full rounded object-cover"
            />
          ) : (
            'No image'
          )}
        </div>

        {listing.images.length > 0 && (
          <div className="mb-4 flex gap-2 overflow-x-auto">
            {listing.images.map((image) => (
              <div key={image.id} className="relative shrink-0">
                <img
                  src={image.url}
                  alt=""
                  className="h-16 w-16 rounded border border-gray-200 object-cover"
                />
                {isOwner && (
                  <button
                    type="button"
                    onClick={() => handleDeleteImage(image.id)}
                    disabled={deleteImage.isPending}
                    className="absolute -right-1 -top-1 flex h-5 w-5 items-center justify-center rounded-full bg-white text-xs text-gray-600 shadow hover:text-red-600"
                    aria-label="Delete photo"
                  >
                    &times;
                  </button>
                )}
              </div>
            ))}
          </div>
        )}

        <h1 className="text-2xl font-semibold text-gray-900">{listing.title}</h1>
        <div className="mt-1 flex items-center gap-2">
          <p className="text-xl font-semibold text-gray-900">${listing.price}</p>
          {listing.status !== 'active' && (
            <span className="rounded bg-gray-200 px-2 py-0.5 text-xs uppercase text-gray-600">
              {listing.status}
            </span>
          )}
        </div>

        <p className="mt-4 whitespace-pre-wrap text-sm text-gray-700">{listing.description}</p>

        <dl className="mt-4 space-y-1 text-sm text-gray-500">
          <div>Category: {listing.category.name}</div>
          <div>Location: {listing.location_label}</div>
          <div>Seller: {listing.seller.display_name}</div>
        </dl>
      </div>

      <div className="flex flex-col gap-4">
        {currentUser && !isOwner && (
          <button
            type="button"
            onClick={handleToggleFavorite}
            className="rounded border border-gray-300 px-3 py-2 text-sm"
          >
            {isFavorited ? 'Remove from favorites' : 'Add to favorites'}
          </button>
        )}

        {isOwner && (
          <div className="flex flex-col gap-2 rounded border border-gray-200 p-3">
            <p className="text-sm font-medium text-gray-700">Manage your listing</p>
            <input
              ref={fileInputRef}
              type="file"
              accept="image/jpeg,image/png,image/webp"
              onChange={handleFileSelected}
              className="hidden"
            />
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              disabled={uploadImage.isPending || listing.images.length >= MAX_IMAGES_PER_LISTING}
              className="rounded border border-gray-300 px-3 py-2 text-sm disabled:opacity-50"
            >
              {uploadImage.isPending
                ? 'Uploading...'
                : listing.images.length >= MAX_IMAGES_PER_LISTING
                  ? `Photo limit reached (${MAX_IMAGES_PER_LISTING})`
                  : 'Add photo'}
            </button>
            {uploadError && <p className="text-sm text-red-600">{uploadError}</p>}
            {listing.status === 'active' && (
              <button
                type="button"
                onClick={handleMarkSold}
                disabled={updateListing.isPending}
                className="rounded border border-gray-300 px-3 py-2 text-sm"
              >
                Mark as sold
              </button>
            )}
            <button
              type="button"
              onClick={handleDelete}
              disabled={deleteListing.isPending}
              className="rounded border border-red-300 px-3 py-2 text-sm text-red-600"
            >
              Delete listing
            </button>
          </div>
        )}

        {canMessage && (
          <form
            onSubmit={handleSendMessage}
            className="flex flex-col gap-2 rounded border border-gray-200 p-3"
          >
            <p className="text-sm font-medium text-gray-700">Message the seller</p>
            <textarea
              value={messageBody}
              onChange={(e) => setMessageBody(e.target.value)}
              required
              rows={3}
              placeholder="Is this still available?"
              className="rounded border border-gray-300 px-3 py-2 text-sm"
            />
            <button
              type="submit"
              disabled={messageSeller.isPending}
              className="rounded bg-gray-900 px-3 py-2 text-sm font-medium text-white disabled:opacity-50"
            >
              {messageSeller.isPending ? 'Sending...' : 'Send message'}
            </button>
            {messageSeller.isSuccess && <p className="text-sm text-green-600">Message sent!</p>}
            {messageSeller.isError && (
              <p className="text-sm text-red-600">Failed to send message.</p>
            )}
          </form>
        )}

        {!currentUser && (
          <p className="text-sm text-gray-500">
            <Link to="/login" className="underline">
              Log in
            </Link>{' '}
            to favorite or message the seller.
          </p>
        )}
      </div>
    </div>
  )
}

export default ListingDetailPage
