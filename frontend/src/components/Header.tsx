import { NavLink } from 'react-router-dom'
import { useCurrentUser, useLogout } from '../hooks/useAuth'

function navLinkClass({ isActive }: { isActive: boolean }) {
  return isActive ? 'font-medium text-black' : 'text-gray-700 hover:text-black'
}

function Header() {
  const { data: user } = useCurrentUser()
  const logout = useLogout()

  return (
    <header className="border-b border-gray-200 bg-white">
      <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
        <NavLink to="/" end className="text-lg font-semibold text-gray-900">
          Marketplace
        </NavLink>
        <nav className="flex items-center gap-4 text-sm text-gray-700">
          {user ? (
            <>
              <NavLink to="/listings/new" className={navLinkClass}>
                Post Item
              </NavLink>
              <NavLink to="/favorites" className={navLinkClass}>
                Favorites
              </NavLink>
              <NavLink to="/messages" className={navLinkClass}>
                Messages
              </NavLink>
              <NavLink to="/listings/mine" className={navLinkClass}>
                My Listings
              </NavLink>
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
              <NavLink to="/login" className={navLinkClass}>
                Log in
              </NavLink>
              <NavLink to="/register" className={navLinkClass}>
                Register
              </NavLink>
            </>
          )}
        </nav>
      </div>
    </header>
  )
}

export default Header
