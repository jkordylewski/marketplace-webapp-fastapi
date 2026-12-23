import { useParams } from 'react-router-dom'

function ListingDetailPage() {
  const { id } = useParams()
  return <p className="text-gray-500">Listing #{id} -- detail page coming soon.</p>
}

export default ListingDetailPage
