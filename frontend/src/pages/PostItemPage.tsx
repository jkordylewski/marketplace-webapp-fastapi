import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useCategories } from '../hooks/useCategories'
import { useCreateListing } from '../hooks/useListings'
import { ApiError } from '../lib/api'

function PostItemPage() {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [price, setPrice] = useState('')
  const [categoryId, setCategoryId] = useState('')
  const [locationLabel, setLocationLabel] = useState('')
  const [error, setError] = useState<string | null>(null)

  const { data: categories } = useCategories()
  const createListing = useCreateListing()
  const navigate = useNavigate()

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError(null)
    createListing.mutate(
      {
        title,
        description,
        price,
        category_id: Number(categoryId),
        location_label: locationLabel,
      },
      {
        onSuccess: (listing) => navigate(`/listings/${listing.id}`),
        onError: (err) => {
          setError(err instanceof ApiError ? String(err.detail) : 'Something went wrong')
        },
      },
    )
  }

  return (
    <div className="mx-auto max-w-lg">
      <h1 className="mb-4 text-xl font-semibold text-gray-900">Post an item</h1>
      <form onSubmit={handleSubmit} className="flex flex-col gap-3">
        <input
          type="text"
          placeholder="Title"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          required
          maxLength={200}
          className="rounded border border-gray-300 px-3 py-2 text-sm"
        />
        <textarea
          placeholder="Description"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          required
          maxLength={5000}
          rows={5}
          className="rounded border border-gray-300 px-3 py-2 text-sm"
        />
        <input
          type="number"
          placeholder="Price"
          value={price}
          onChange={(e) => setPrice(e.target.value)}
          required
          min="0.01"
          step="0.01"
          className="rounded border border-gray-300 px-3 py-2 text-sm"
        />
        <select
          value={categoryId}
          onChange={(e) => setCategoryId(e.target.value)}
          required
          className="rounded border border-gray-300 px-3 py-2 text-sm"
        >
          <option value="" disabled>
            Select a category
          </option>
          {categories?.map((category) => (
            <option key={category.id} value={category.id}>
              {category.name}
            </option>
          ))}
        </select>
        <input
          type="text"
          placeholder="Location (e.g. Austin, TX)"
          value={locationLabel}
          onChange={(e) => setLocationLabel(e.target.value)}
          required
          className="rounded border border-gray-300 px-3 py-2 text-sm"
        />
        {error && <p className="text-sm text-red-600">{error}</p>}
        <button
          type="submit"
          disabled={createListing.isPending}
          className="rounded bg-gray-900 px-3 py-2 text-sm font-medium text-white disabled:opacity-50"
        >
          {createListing.isPending ? 'Posting...' : 'Post item'}
        </button>
      </form>
    </div>
  )
}

export default PostItemPage
