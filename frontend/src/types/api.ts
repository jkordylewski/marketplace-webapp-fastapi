export interface Category {
  id: number
  name: string
  slug: string
}

export interface SellerSummary {
  id: number
  display_name: string
}

export interface ListingImage {
  id: number
  url: string
  position: number
}

export type ListingStatus = 'active' | 'sold' | 'removed'

export interface Listing {
  id: number
  title: string
  description: string
  // Decimal serializes as a JSON string (Pydantic default), not a number --
  // keep it a string here too and render it directly, rather than round-
  // tripping through a JS float for display.
  price: string
  status: ListingStatus
  category: Category
  seller: SellerSummary
  location_label: string
  latitude: number
  longitude: number
  distance_km: number | null
  images: ListingImage[]
  created_at: string
  updated_at: string
}

export interface Page<T> {
  items: T[]
  page: number
  size: number
  total: number
}

export interface User {
  id: number
  email: string
  display_name: string
  created_at: string
}

export interface Message {
  id: number
  conversation_id: number
  sender_id: number
  body: string
  created_at: string
  read_at: string | null
}

export interface ConversationListingSummary {
  id: number
  title: string
  price: string
  location_label: string
}

export interface ConversationSummary {
  id: number
  listing: ConversationListingSummary
  other_party: SellerSummary
  last_message: Message | null
  unread_count: number
  created_at: string
}

export interface ConversationDetail {
  id: number
  listing: ConversationListingSummary
  buyer: SellerSummary
  seller: SellerSummary
  messages: Message[]
  created_at: string
}
