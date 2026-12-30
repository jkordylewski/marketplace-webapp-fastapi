import { Link } from 'react-router-dom'
import { useConversations } from '../hooks/useConversations'

function ConversationsPage() {
  const { data: conversations, isLoading, isError } = useConversations()

  return (
    <div>
      <h1 className="mb-4 text-xl font-semibold text-gray-900">Messages</h1>

      {isLoading && <p className="text-gray-500">Loading...</p>}
      {isError && <p className="text-red-600">Failed to load conversations.</p>}
      {conversations && conversations.length === 0 && (
        <p className="text-gray-500">No conversations yet.</p>
      )}

      <div className="divide-y divide-gray-200 rounded-lg border border-gray-200 bg-white">
        {conversations?.map((conversation) => (
          <Link
            key={conversation.id}
            to={`/messages/${conversation.id}`}
            className="flex items-center justify-between gap-4 px-4 py-3 hover:bg-gray-50"
          >
            <div className="min-w-0">
              <p className="truncate font-medium text-gray-900">
                {conversation.other_party.display_name}
                <span className="font-normal text-gray-500">
                  {' '}
                  &middot; {conversation.listing.title}
                </span>
              </p>
              {conversation.last_message && (
                <p className="truncate text-sm text-gray-500">
                  {conversation.last_message.body}
                </p>
              )}
            </div>
            {conversation.unread_count > 0 && (
              <span className="shrink-0 rounded-full bg-blue-600 px-2 py-0.5 text-xs font-medium text-white">
                {conversation.unread_count}
              </span>
            )}
          </Link>
        ))}
      </div>
    </div>
  )
}

export default ConversationsPage
