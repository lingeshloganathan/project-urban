import { Navigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';

/**
 * Restricts routes to specific roles.
 * Redirects to appropriate dashboard if role doesn't match.
 * @param {string[]} allowedRoles - Array of allowed roles (e.g., ['user'], ['professional'], ['admin'])
 */
const RoleRoute = ({ children, allowedRoles }) => {
    const { user, loading } = useAuth();

    if (loading) {
        return (
            <div style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                minHeight: 'calc(100vh - 64px)',
            }}>
                <div className="spinner"></div>
            </div>
        );
    }

    const userRole = user?.role || 'user';

    if (!allowedRoles.includes(userRole)) {
        // Redirect to the appropriate home page for their role
        if (userRole === 'admin') return <Navigate to="/admin" replace />;
        if (userRole === 'professional') return <Navigate to="/professional/dashboard" replace />;
        return <Navigate to="/" replace />;
    }

    return children;
};

export default RoleRoute;
