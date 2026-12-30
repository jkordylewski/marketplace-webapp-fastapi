import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { useCurrentUser } from '../hooks/useAuth'
import { useConversation, useReplyToConversation } from '../hooks/useConversations'

function ConversationThreadPage() {
  const { id } = useParams()
  const conversationId = Number(id)
  const { data: user } = useCurrentUser()
  const { data: conversation, isLoading, isError } = useConversation(conversationId)
  const reply = useReplyToConversation(conversationId)
  const [body, setBody] = useState('')

  function handleSend(e: React.FormEvent) {
    e.preventDefault()
    reply.mutate(body, { onSuccess: () => setBody('') })
  }

  if (isLoading) return <p className="text-gray-500">Loading...</p>
  if (isError || !conversation) {
    return <p className="text-red-600">Could not load this conversation.</p>
  }

  const otherParty = user?.id === conversation.buyer.id ? conversation.seller : conversation.buyer

  return (
    <div className="mx-auto flex max-w-2xl flex-col gap-4">
      <div>
        <Link to="/messages" className="text-sm text-gray-500 hover:underline">
          &larr; Back to messages
        </Link>
        <h1 className="text-xl font-semibold text-gray-900">
          {otherParty.display_name}{' '}
          <span className="font-normal text-gray-500">
            &middot;{' '}
            <Link to={`/listings/${conversation.listing.id}`} className="hover:underline">
              {conversation.listing.title}
            </Link>
          </span>
        </h1>
      </div>

      <div className="flex flex-col gap-2 rounded-lg border border-gray-200 bg-white p-4">
        {conversation.messages.map((message) => {
          const isMine = message.sender_id === user?.id
          return (
            <div
              key={message.id}
              className={`max-w-[80%] rounded-lg px-3 py-2 text-sm ${
                isMine ? 'self-end bg-gray-900 text-white' : 'self-start bg-gray-100 text-gray-900'
              }`}
            >
              {message.body}
            </div>
          )
        })}
      </div>

      <form onSubmit={handleSend} className="flex flex-col gap-2">
        <textarea
          value={body}
          onChange={(e) => setBody(e.target.value)}
          required
          rows={3}
          placeholder="Write a reply..."
          className="rounded border border-gray-300 px-3 py-2 text-sm"
        />
        <button
          type="submit"
          disabled={reply.isPending}
          className="self-start rounded bg-gray-900 px-3 py-2 text-sm font-medium text-white disabled:opacity-50"
        >
          {reply.isPending ? 'Sending...' : 'Send'}
        </button>
        {reply.isError && <p className="text-sm text-red-600">Failed to send message.</p>}
      </form>
    </div>
  )
}

export default ConversationThreadPage
