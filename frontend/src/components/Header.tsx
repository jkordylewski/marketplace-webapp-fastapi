import { Link } from 'react-router-dom'
import { useCurrentUser, useLogout } from '../hooks/useAuth'

function Header() {
  const { data: user } = useCurrentUser()
  const logout = useLogout()

  return (
    <header className="border-b border-gray-200 bg-white">
      <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
        <Link to="/" className="text-lg font-semibold text-gray-900">
          Marketplace
        </Link>
        <nav className="flex items-center gap-4 text-sm text-gray-700">
          {user ? (
            <>
              <Link to="/listings/new" className="hover:text-black">
                Post Item
              </Link>
              <Link to="/favorites" className="hover:text-black">
                Favorites
              </Link>
              <Link to="/messages" className="hover:text-black">
                Messages
              </Link>
              <Link to="/listings/mine" className="hover:text-black">
                My Listings
              </Link>
              <span className="text-gray-400">{user.display_name}</span>
              <button
                type="button"
                onClick={() => logout.mutate()}
                className="hover:text-black"
              >
                Log out
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="hover:text-black">
                Log in
              </Link>
              <Link to="/register" className="hover:text-black">
                Register
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  )
}

export default Header
