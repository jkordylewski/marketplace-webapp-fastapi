import { Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import RequireAuth from './components/RequireAuth'
import BrowsePage from './pages/BrowsePage'
import ConversationsPage from './pages/ConversationsPage'
import ConversationThreadPage from './pages/ConversationThreadPage'
import FavoritesPage from './pages/FavoritesPage'
import ListingDetailPage from './pages/ListingDetailPage'
import LoginPage from './pages/LoginPage'
import MyListingsPage from './pages/MyListingsPage'
import PostItemPage from './pages/PostItemPage'
import RegisterPage from './pages/RegisterPage'

function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<BrowsePage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        <Route element={<RequireAuth />}>
          <Route path="/listings/new" element={<PostItemPage />} />
          <Route path="/listings/mine" element={<MyListingsPage />} />
          <Route path="/favorites" element={<FavoritesPage />} />
          <Route path="/messages" element={<ConversationsPage />} />
          <Route path="/messages/:id" element={<ConversationThreadPage />} />
        </Route>

        {/* Declared after /listings/new: React Router v6 ranks static
            segments above dynamic ones regardless of order, but keeping
            the more specific route listed first reads more clearly. */}
        <Route path="/listings/:id" element={<ListingDetailPage />} />
      </Route>
    </Routes>
  )
}

export default App
