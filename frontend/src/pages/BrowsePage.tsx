import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import ListingCard from '../components/ListingCard'
import Pagination from '../components/Pagination'
import { useCategories } from '../hooks/useCategories'
import { api } from '../lib/api'
import type { Listing, Page } from '../types/api'

const PAGE_SIZE = 20

function BrowsePage() {
  const [categoryId, setCategoryId] = useState('')
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(1)

  const { data: categories } = useCategories()

  const { data, isLoading, isError } = useQuery<Page<Listing>>({
    queryKey: ['listings', { categoryId, search, page }],
    queryFn: () => {
      const params = new URLSearchParams({ page: String(page), size: String(PAGE_SIZE) })
      if (categoryId) params.set('category_id', categoryId)
      if (search) params.set('q', search)
      return api.get<Page<Listing>>(`/listings?${params.toString()}`)
    },
  })

  const totalPages = data ? Math.max(1, Math.ceil(data.total / data.size)) : 1

  return (
    <div>
      <div className="mb-6 flex flex-wrap gap-3">
        <input
          type="text"
          placeholder="Search listings..."
          value={search}
          onChange={(e) => {
            setSearch(e.target.value)
            setPage(1)
          }}
          className="rounded border border-gray-300 px-3 py-2 text-sm"
        />
        <select
          value={categoryId}
          onChange={(e) => {
            setCategoryId(e.target.value)
            setPage(1)
          }}
          className="rounded border border-gray-300 px-3 py-2 text-sm"
        >
          <option value="">All categories</option>
          {categories?.map((category) => (
            <option key={category.id} value={category.id}>
              {category.name}
            </option>
          ))}
        </select>
      </div>

      {isLoading && <p className="text-gray-500">Loading...</p>}
      {isError && <p className="text-red-600">Failed to load listings.</p>}
      {data && data.items.length === 0 && (
        <p className="text-gray-500">No listings found.</p>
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

export default BrowsePage
