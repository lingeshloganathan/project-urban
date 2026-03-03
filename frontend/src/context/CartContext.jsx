import { createContext, useContext, useState, useEffect } from 'react';

const CartContext = createContext(null);

export const useCart = () => {
    const context = useContext(CartContext);
    if (!context) {
        throw new Error('useCart must be used within CartProvider');
    }
    return context;
};

export const CartProvider = ({ children }) => {
    const [items, setItems] = useState(() => {
        const stored = localStorage.getItem('cart_items');
        return stored ? JSON.parse(stored) : [];
    });

    // Persist cart to localStorage
    useEffect(() => {
        localStorage.setItem('cart_items', JSON.stringify(items));
    }, [items]);

    const addToCart = (service, quantity = 1) => {
        setItems(prev => {
            const existing = prev.find(item => item.id === service.id);
            if (existing) {
                return prev.map(item =>
                    item.id === service.id
                        ? { ...item, quantity: item.quantity + quantity }
                        : item
                );
            }
            return [...prev, {
                id: service.id,
                name: service.name,
                price: parseFloat(service.effective_price || service.price),
                original_price: parseFloat(service.price),
                discounted_price: service.discounted_price ? parseFloat(service.discounted_price) : null,
                duration_minutes: service.duration_minutes,
                category_name: service.category_name || 'Service',
                image: service.image || null,
                quantity,
            }];
        });
    };

    const removeFromCart = (serviceId) => {
        setItems(prev => prev.filter(item => item.id !== serviceId));
    };

    const updateQuantity = (serviceId, quantity) => {
        if (quantity <= 0) {
            removeFromCart(serviceId);
            return;
        }
        setItems(prev =>
            prev.map(item =>
                item.id === serviceId ? { ...item, quantity } : item
            )
        );
    };

    const clearCart = () => {
        setItems([]);
    };

    const getSubtotal = () => {
        return items.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    };

    const getTaxes = () => {
        return Math.round(getSubtotal() * 0.02); // 2% taxes
    };

    const getTotal = () => {
        return getSubtotal() + getTaxes();
    };

    const getItemCount = () => {
        return items.reduce((sum, item) => sum + item.quantity, 0);
    };

    const value = {
        items,
        addToCart,
        removeFromCart,
        updateQuantity,
        clearCart,
        getSubtotal,
        getTaxes,
        getTotal,
        getItemCount,
    };

    return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
};

export default CartContext;
