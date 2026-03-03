import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { AuthProvider, useAuth } from './context/AuthContext';
import { CartProvider } from './context/CartContext';
import Navigation from './components/common/Navigation';
import Footer from './components/common/Footer';
import ProtectedRoute from './components/common/ProtectedRoute';
import RoleRoute from './components/common/RoleRoute';
import ScrollToTop from './components/common/ScrollToTop';
import Home from './pages/Home';
import Login from './pages/Login';
import Register from './pages/Register';
import Services from './pages/Services';
import ServiceDetail from './pages/ServiceDetail';
import Cart from './pages/Cart';
import Checkout from './pages/Checkout';
import BookingConfirmation from './pages/BookingConfirmation';
import Search from './pages/Search';
import Profile from './pages/Profile';
import ProfessionalDashboard from './pages/ProfessionalDashboard';
import AdminDashboard from './pages/AdminDashboard';
import CategoryDetail from './pages/CategoryDetail';
import ForgotPassword from './pages/ForgotPassword';
import './index.css';

// Redirects "/" to the correct dashboard based on user role
const HomeRedirect = () => {
  const { user } = useAuth();
  const role = user?.role || 'user';
  if (role === 'admin') return <Navigate to="/admin" replace />;
  if (role === 'professional') return <Navigate to="/professional/dashboard" replace />;
  return <Home />;
};

function App() {
  return (
    <AuthProvider>
      <CartProvider>
        <Router>
          <div className="app">
            <ScrollToTop />
            <Navigation />
            <main>
              <Routes>
                {/* Public routes — only login & register */}
                <Route path="/login" element={<Login />} />
                <Route path="/register" element={<Register />} />
                <Route path="/forgot-password" element={<ForgotPassword />} />

                {/* Protected: Home redirects by role */}
                <Route path="/" element={
                  <ProtectedRoute><HomeRedirect /></ProtectedRoute>
                } />
                <Route path="/profile" element={
                  <ProtectedRoute><Profile /></ProtectedRoute>
                } />

                {/* User routes */}
                <Route path="/services" element={
                  <ProtectedRoute><RoleRoute allowedRoles={['user', 'admin']}><Services /></RoleRoute></ProtectedRoute>
                } />
                <Route path="/category/:slug" element={
                  <ProtectedRoute><RoleRoute allowedRoles={['user', 'admin']}><CategoryDetail /></RoleRoute></ProtectedRoute>
                } />
                <Route path="/service/:id" element={
                  <ProtectedRoute><RoleRoute allowedRoles={['user', 'admin']}><ServiceDetail /></RoleRoute></ProtectedRoute>
                } />
                <Route path="/search" element={
                  <ProtectedRoute><RoleRoute allowedRoles={['user']}><Search /></RoleRoute></ProtectedRoute>
                } />
                <Route path="/cart" element={
                  <ProtectedRoute><RoleRoute allowedRoles={['user']}><Cart /></RoleRoute></ProtectedRoute>
                } />
                <Route path="/checkout" element={
                  <ProtectedRoute><RoleRoute allowedRoles={['user']}><Checkout /></RoleRoute></ProtectedRoute>
                } />
                <Route path="/booking-confirmation" element={
                  <ProtectedRoute><BookingConfirmation /></ProtectedRoute>
                } />

                {/* Professional routes */}
                <Route path="/professional/dashboard" element={
                  <ProtectedRoute><RoleRoute allowedRoles={['professional']}><ProfessionalDashboard /></RoleRoute></ProtectedRoute>
                } />

                {/* Admin routes */}
                <Route path="/admin" element={
                  <ProtectedRoute><RoleRoute allowedRoles={['admin']}><AdminDashboard /></RoleRoute></ProtectedRoute>
                } />

                {/* Catch-all redirect to login */}
                <Route path="*" element={<Navigate to="/login" replace />} />
              </Routes>
            </main>
            <Footer />
            <Toaster
              position="top-right"
              toastOptions={{
                duration: 4000,
                style: {
                  background: '#FFFFFF',
                  color: '#1A1A2E',
                  border: '1px solid #E5E7EB',
                  borderRadius: '12px',
                  boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.08)',
                },
                success: { iconTheme: { primary: '#22C55E', secondary: '#FFFFFF' } },
                error: { iconTheme: { primary: '#EF4444', secondary: '#FFFFFF' } },
              }}
            />
          </div>
        </Router>
      </CartProvider>
    </AuthProvider>
  );
}

export default App;
